"""Inference with a 'not sure' option and a Grad-CAM heatmap."""
import json
from pathlib import Path

import numpy as np
import torch
from PIL import Image

from src.common import SIZE, build_model, normalise, to_square

MODELS = Path(__file__).resolve().parents[1] / "models"


def split_name(name: str):
    plant, condition = name.split("___")
    plant = plant.replace("_", " ").replace(" (including sour)", "").replace(" (maize)", "")
    plant = "Bell pepper" if plant.startswith("Pepper") else plant
    return plant, condition.replace("_", " ").strip().capitalize()


class LeafModel:
    def __init__(self, folder: Path = MODELS):
        self.classes = json.loads((folder / "classes.json").read_text())
        self.report = json.loads((folder / "metrics.json").read_text())
        eval_file = folder / "eval.json"
        self.evaluation = json.loads(eval_file.read_text()) if eval_file.exists() else {}
        self.model = build_model(len(self.classes))
        self.model.load_state_dict(torch.load(folder / "model.pt", map_location="cpu",
                                              weights_only=True))
        self.model.eval()

    def _tensor(self, image: Image.Image) -> torch.Tensor:
        array = to_square(image, SIZE).copy()
        return normalise(torch.from_numpy(array).permute(2, 0, 1)[None])

    @property
    def crops(self):
        return sorted({split_name(c)[0] for c in self.classes})

    def predict(self, image: Image.Image, top: int = 3, crop: str | None = None) -> dict:
        """Flip-averaged prediction. `crop` restricts the answer to that plant's classes."""
        batch = self._tensor(image)
        views = torch.cat([batch, batch.flip(3), batch.flip(2)])
        with torch.no_grad():
            probability = torch.softmax(self.model(views) / self.report["temperature"], 1).mean(0)
        if crop:
            mask = torch.tensor([split_name(c)[0] == crop for c in self.classes],
                                dtype=probability.dtype)
            probability = probability * mask
            probability = probability / probability.sum()
        modes = self.evaluation.get("modes", {})
        mode = modes.get("crop_tta" if crop else "tta")
        threshold = mode["threshold"] if mode else self.report["threshold"]
        values, indexes = probability.topk(top)
        results = []
        for value, index in zip(values.tolist(), indexes.tolist()):
            plant, condition = split_name(self.classes[index])
            results.append({"index": index, "class": self.classes[index], "plant": plant,
                            "condition": condition, "confidence": value})
        return {"sure": results[0]["confidence"] >= threshold, "results": results}

    def heatmap(self, image: Image.Image, index: int) -> Image.Image:
        """Grad-CAM: which regions pushed the model towards class `index`."""
        features = self.model.forward_features(self._tensor(image))
        features.retain_grad()
        self.model.forward_head(features)[0, index].backward()
        weights = features.grad.mean(dim=(2, 3), keepdim=True)
        cam = torch.relu((weights * features).sum(1))[0].detach().numpy()
        self.model.zero_grad()
        cam = cam / cam.max() if cam.max() > 0 else cam
        base = image.convert("RGB")
        base.thumbnail((800, 800))
        heat = np.asarray(Image.fromarray((cam * 255).astype(np.uint8)).resize(
            base.size, Image.BICUBIC), dtype=np.float32) / 255
        colour = np.stack([np.ones_like(heat), 1 - heat, np.zeros_like(heat)], -1) * 255
        alpha = (heat * 0.65)[..., None]
        blended = np.asarray(base, np.float32) * (1 - alpha) + colour * alpha
        return Image.fromarray(blended.astype(np.uint8))
