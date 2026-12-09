"""Detailed evaluation on real-world photos -> models/eval.json.

Compares plain inference, flip-averaging (TTA) and crop-restricted inference.
Settings are chosen on validation photos; numbers are reported on test photos.
Usage: python -m src.evaluate <cache dir>
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import torch

from src.common import SIZE, build_model, normalise
from src.predict import MODELS, split_name
from torchvision.transforms import v2

PLAIN = v2.Resize((SIZE, SIZE), antialias=True)


@torch.no_grad()
def probabilities(model, x, temperature, tta):
    out = []
    for i in range(0, len(x), 64):
        batch = torch.stack([PLAIN(torch.from_numpy(np.array(a)).permute(2, 0, 1))
                             for a in x[i:i + 64]])
        views = [batch] + ([batch.flip(3), batch.flip(2)] if tta else [])
        out.append(torch.stack([torch.softmax(model(normalise(v)) / temperature, 1)
                                for v in views]).mean(0))
    return torch.cat(out)


def restrict(prob, y_crop, crop_of):
    mask = torch.tensor([[c == t for c in crop_of] for t in y_crop], dtype=prob.dtype)
    prob = prob * mask
    return prob / prob.sum(1, keepdim=True)


def summarise(prob, y, y_crop=None, crop_of=None, threshold=None):
    prob = restrict(prob, y_crop, crop_of) if y_crop is not None else prob
    conf, pred = prob.max(1)
    return conf.numpy(), pred.numpy()


def main(cache):
    cache = Path(cache)
    classes = json.loads((MODELS / "classes.json").read_text())
    report = json.loads((MODELS / "metrics.json").read_text())
    crop_of = [split_name(c)[0] for c in classes]
    model = build_model(len(classes))
    model.load_state_dict(torch.load(MODELS / "model.pt", map_location="cpu",
                                     weights_only=True))
    model.eval()
    t = report["temperature"]
    data = {k: (np.load(cache / f"field_{k}_x.npy", mmap_mode="r"),
                np.load(cache / f"field_{k}_y.npy")) for k in ("val", "test")}

    modes, results = {"plain": (False, False), "tta": (True, False),
                      "crop": (False, True), "crop_tta": (True, True)}, {}
    for name, (tta, crop) in modes.items():
        got = {}
        for part in ("val", "test"):
            x, y = data[part]
            prob = probabilities(model, x, t, tta)
            y_crop = [crop_of[i] for i in y] if crop else None
            conf, pred = summarise(prob, y, y_crop, crop_of)
            got[part] = (conf, pred, y)
        conf, pred, y = got["val"]
        threshold = 0.95
        for cut in np.arange(0.30, 0.96, 0.01):
            answered = conf >= cut
            if answered.any() and (pred == y)[answered].mean() >= 0.80:
                threshold = float(cut)
                break
        conf, pred, y = got["test"]
        answered = conf >= threshold
        results[name] = {
            "accuracy": float((pred == y).mean()),
            "threshold": round(threshold, 2),
            "answered": float(answered.mean()),
            "accuracy_when_answered":
                float((pred == y)[answered].mean()) if answered.any() else 0.0}
        print(name, json.dumps(results[name]), flush=True)
        if name == "plain":
            plain = (pred, y)

    pred, y = plain
    per_class = []
    for index, label in enumerate(classes):
        mask = y == index
        if mask.any():
            plant, condition = split_name(label)
            per_class.append({"plant": plant, "condition": condition,
                              "n": int(mask.sum()),
                              "accuracy": float((pred[mask] == index).mean())})
    confusions = Counter((int(a), int(b)) for a, b in zip(y, pred) if a != b)
    pairs = [{"true": " ".join(split_name(classes[a])), "predicted": " ".join(split_name(classes[b])),
              "count": n} for (a, b), n in confusions.most_common(8)]
    out = {"modes": results, "per_class": per_class, "top_confusions": pairs}
    (MODELS / "eval.json").write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main(*sys.argv[1:])
