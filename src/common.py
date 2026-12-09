"""Model, preprocessing and class names shared by training and the app."""
import numpy as np
import timm
import torch
from PIL import Image

SIZE = 160
MEAN = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
STD = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)


def build_model(num_classes, weights=None):
    """MobileNetV3-Large; `weights` is an ImageNet state dict."""
    model = timm.create_model("mobilenetv3_large_100", pretrained=False)
    if weights:
        model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
    model.reset_classifier(num_classes)
    return model


def to_square(image: Image.Image, side: int) -> np.ndarray:
    return np.asarray(image.convert("RGB").resize((side, side), Image.BILINEAR))


def normalise(batch: torch.Tensor) -> torch.Tensor:
    """uint8/0-255 NCHW -> normalised float."""
    return (batch.float() / 255 - MEAN) / STD
