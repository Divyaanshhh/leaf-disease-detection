import json
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from src.advice import advice_for
from src.data import FIELD_TO_LAB
from src.predict import LeafModel, split_name


@pytest.fixture(scope="module")
def model():
    return LeafModel()


def image(seed=0, size=(300, 240)):
    rng = np.random.default_rng(seed)
    return Image.fromarray(rng.integers(0, 255, (*size[::-1], 3), dtype=np.uint8))


def test_every_field_folder_maps_to_a_known_class(model):
    assert set(FIELD_TO_LAB.values()) <= set(model.classes)


def test_prediction_is_a_valid_distribution(model):
    out = model.predict(image())
    confidences = [r["confidence"] for r in out["results"]]
    assert confidences == sorted(confidences, reverse=True)
    assert 0 < sum(confidences) <= 1.0001 and isinstance(out["sure"], bool)


def test_random_noise_is_not_confidently_diagnosed(model):
    assert not model.predict(image())["sure"]


def test_heatmap_keeps_image_shape(model):
    img = image(size=(300, 240))
    assert model.heatmap(img, 0).size == img.size


def test_every_class_has_advice_and_a_readable_name(model):
    for name in model.classes:
        assert advice_for(name)
        plant, condition = split_name(name)
        assert plant and condition


def test_metrics_report_both_domains(model):
    report = model.report
    for key in ("lab_only", "field_adapted"):
        assert {"lab", "field"} <= set(report[key])


def test_guide_covers_every_condition(model):
    from src.content import GUIDE
    for name in model.classes:
        assert split_name(name)[1].lower() in GUIDE


def test_hindi_advice_exists_for_every_class(model):
    for name in model.classes:
        assert advice_for(name, "hi") and advice_for(name, "en")


def test_crop_filter_only_returns_that_crop(model):
    out = model.predict(image(), top=3, crop="Tomato")
    assert {r["plant"] for r in out["results"]} == {"Tomato"}
    assert abs(sum(r["confidence"] for r in out["results"]) - 1) < 0.01 or len(out["results"]) == 3
    assert "Tomato" in model.crops and len(model.crops) == 14
