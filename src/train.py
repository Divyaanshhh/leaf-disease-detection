"""Train a lab-only model, adapt it to field photos, and compare both.

Usage: python -m src.train <cache dir> <ImageNet weights>
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
from sklearn.metrics import f1_score
from torch.utils.data import DataLoader, Dataset
from torchvision.transforms import v2

from src.common import SIZE, build_model, normalise

OUT = Path(__file__).resolve().parents[1] / "models"
AUGMENT = v2.Compose([
    v2.RandomResizedCrop(SIZE, scale=(0.5, 1.0), antialias=True),
    v2.RandomHorizontalFlip(), v2.RandomVerticalFlip(),
    v2.RandomRotation(30),
    v2.ColorJitter(0.4, 0.4, 0.3, 0.03),
    v2.RandomApply([v2.GaussianBlur(5, (0.1, 1.5))], p=0.2),
])
PLAIN = v2.Resize((SIZE, SIZE), antialias=True)


class Images(Dataset):
    def __init__(self, x, y, transform):
        self.x, self.y, self.transform = x, y, transform

    def __len__(self):
        return len(self.y)

    def __getitem__(self, i):
        image = torch.from_numpy(np.array(self.x[i])).permute(2, 0, 1)
        return self.transform(image), int(self.y[i])


def load(cache, name):
    return (np.load(cache / f"{name}_x.npy", mmap_mode="r"),
            np.load(cache / f"{name}_y.npy"))


@torch.no_grad()
def logits_for(model, data):
    model.eval()
    loader = DataLoader(Images(*data, PLAIN), batch_size=64)
    return torch.cat([model(normalise(x)) for x, _ in loader])


def fit(model, x, y, epochs, lr, tag):
    torch.set_num_threads(2)
    loader = DataLoader(Images(x, y, AUGMENT), batch_size=48, shuffle=True,
                        num_workers=2, drop_last=True)
    optimiser = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.05)
    schedule = torch.optim.lr_scheduler.OneCycleLR(
        optimiser, lr, total_steps=epochs * len(loader), pct_start=0.2)
    loss_fn = torch.nn.CrossEntropyLoss(label_smoothing=0.05)
    for epoch in range(epochs):
        model.train()
        start, total = time.time(), 0.0
        for step, (images, labels) in enumerate(loader):
            optimiser.zero_grad()
            loss = loss_fn(model(normalise(images)), labels)
            loss.backward()
            optimiser.step()
            schedule.step()
            total += loss.item()
            if step % 50 == 0:
                print(f"{tag} epoch {epoch + 1} step {step}/{len(loader)} "
                      f"loss {loss.item():.2f}", flush=True)
        print(f"{tag} epoch {epoch + 1} done, mean loss {total / len(loader):.3f}, "
              f"{time.time() - start:.0f}s", flush=True)


def scores(logits, y):
    predicted = logits.argmax(1).numpy()
    return {"accuracy": float((predicted == y).mean()),
            "macro_f1": float(f1_score(y, predicted, average="macro",
                                       labels=np.unique(y))),
            "n": len(y)}


def main(cache, weights):
    cache = Path(cache)
    torch.manual_seed(42)
    OUT.mkdir(exist_ok=True)
    classes = json.loads((cache / "classes.json").read_text())
    names = ["lab_train", "lab_val", "lab_test", "field_train", "field_val", "field_test"]
    data = {n: load(cache, n) for n in names}
    report = {"sizes": {n: len(d[1]) for n, d in data.items()}}

    def evaluate(model, key):
        report[key] = {part: scores(logits_for(model, data[f"{part}_test"]),
                                    data[f"{part}_test"][1]) for part in ("lab", "field")}
        print(key, json.dumps(report[key]), flush=True)

    model = build_model(len(classes), weights)
    fit(model, *data["lab_train"], epochs=4, lr=1e-3, tag="lab")
    torch.save(model.state_dict(), OUT / "lab_only.pt")
    evaluate(model, "lab_only")

    # Adapt: field photos (repeated 3x) mixed with some lab photos to avoid forgetting
    (lx, ly), (fx, fy) = data["lab_train"], data["field_train"]
    keep = np.random.default_rng(1).choice(len(ly), 4000, replace=False)
    x = np.concatenate([np.array(lx[np.sort(keep)])] + [np.array(fx)] * 3)
    y = np.concatenate([ly[np.sort(keep)]] + [fy] * 3)
    fit(model, x, y, epochs=5, lr=4e-4, tag="field")
    torch.save(model.state_dict(), OUT / "model.pt")
    evaluate(model, "field_adapted")

    # Confidence calibration and the "not sure" cut-off, chosen on validation photos only
    val_logits = logits_for(model, data["field_val"])
    val_y = torch.from_numpy(data["field_val"][1])
    temperatures = np.arange(0.5, 4.01, 0.05)
    temperature = float(min(temperatures, key=lambda t: torch.nn.functional.cross_entropy(
        val_logits / t, val_y).item()))
    confidence, predicted = torch.softmax(val_logits / temperature, 1).max(1)
    correct = (predicted == val_y).numpy()
    threshold = 0.95
    for t in np.arange(0.30, 0.96, 0.01):
        answered = confidence.numpy() >= t
        if answered.any() and correct[answered].mean() >= 0.80:
            threshold = float(t)
            break
    report.update(temperature=temperature, threshold=threshold)
    for part in ("lab", "field"):
        x_test, y_test = data[f"{part}_test"]
        conf, pred = torch.softmax(
            logits_for(model, (x_test, y_test)) / temperature, 1).max(1)
        answered = conf.numpy() >= threshold
        report[f"selective_{part}"] = {
            "answered": float(answered.mean()),
            "accuracy_when_answered":
                float((pred.numpy() == y_test)[answered].mean()) if answered.any() else 0}
    (OUT / "classes.json").write_text(json.dumps(classes))
    (OUT / "metrics.json").write_text(json.dumps(report, indent=2))
    print("DONE", json.dumps(report), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
