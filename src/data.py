"""Index PlantVillage (lab) and PlantDoc (field) and cache them as arrays.

Usage: python -m src.data <PlantVillage repo> <PlantDoc repo> <cache dir>
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from src.common import to_square

CACHE_SIDE = 192
PER_CLASS = 420
# PlantDoc folder name -> PlantVillage class name
FIELD_TO_LAB = {
    "Apple Scab Leaf": "Apple___Apple_scab", "Apple leaf": "Apple___healthy",
    "Apple rust leaf": "Apple___Cedar_apple_rust",
    "Bell_pepper leaf": "Pepper,_bell___healthy",
    "Bell_pepper leaf spot": "Pepper,_bell___Bacterial_spot",
    "Blueberry leaf": "Blueberry___healthy",
    "Cherry leaf": "Cherry_(including_sour)___healthy",
    "Corn Gray leaf spot": "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot",
    "Corn leaf blight": "Corn_(maize)___Northern_Leaf_Blight",
    "Corn rust leaf": "Corn_(maize)___Common_rust_",
    "Peach leaf": "Peach___healthy", "Potato leaf early blight": "Potato___Early_blight",
    "Potato leaf late blight": "Potato___Late_blight",
    "Raspberry leaf": "Raspberry___healthy", "Soyabean leaf": "Soybean___healthy",
    "Squash Powdery mildew leaf": "Squash___Powdery_mildew",
    "Strawberry leaf": "Strawberry___healthy",
    "Tomato Early blight leaf": "Tomato___Early_blight",
    "Tomato Septoria leaf spot": "Tomato___Septoria_leaf_spot",
    "Tomato leaf": "Tomato___healthy",
    "Tomato leaf bacterial spot": "Tomato___Bacterial_spot",
    "Tomato leaf late blight": "Tomato___Late_blight",
    "Tomato leaf mosaic virus": "Tomato___Tomato_mosaic_virus",
    "Tomato leaf yellow virus": "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
    "Tomato mold leaf": "Tomato___Leaf_Mold",
    "Tomato two spotted spider mites leaf": "Tomato___Spider_mites Two-spotted_spider_mite",
    "grape leaf": "Grape___healthy", "grape leaf black rot": "Grape___Black_rot",
}


def difference_hash(image):
    g = np.asarray(image.convert("L").resize((9, 8)), dtype=np.int16)
    return (g[:, 1:] > g[:, :-1]).tobytes()


def save(out, name, paths, labels, side=CACHE_SIDE):
    images = np.zeros((len(paths), side, side, 3), np.uint8)
    for i, path in enumerate(paths):
        with Image.open(path) as image:
            images[i] = to_square(image, side)
    np.save(out / f"{name}_x.npy", images)
    np.save(out / f"{name}_y.npy", np.array(labels))
    print(name, len(paths), flush=True)


def main(lab_root, field_root, out):
    lab_root, field_root, out = Path(lab_root), Path(field_root), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)
    classes = sorted(p.name for p in (lab_root / "raw" / "color").iterdir())
    (out / "classes.json").write_text(json.dumps(classes))

    # Several photos can show the same physical leaf: keep them on one side of the split
    leaf_map = json.loads((lab_root / "leaf-map.json").read_text())
    splits = {"lab_train": ([], []), "lab_val": ([], []), "lab_test": ([], [])}
    for label, name in enumerate(classes):
        groups = {}
        for path in sorted((lab_root / "raw" / "color" / name).iterdir()):
            key = path.stem.split("___")[-1].lower().strip()
            ids = [v for v in leaf_map.get(key, []) if v.startswith(name + ":::")]
            groups.setdefault(ids[0] if ids else path.name, []).append(path)
        order = list(groups.values())
        rng.shuffle(order)
        total = min(PER_CLASS, sum(map(len, order)))
        taken = 0
        for group in order:
            if taken >= total:
                break
            split = ("lab_train" if taken < 0.8 * total
                     else "lab_val" if taken < 0.9 * total else "lab_test")
            group = group[: total - taken]
            splits[split][0].extend(group)
            splits[split][1].extend([label] * len(group))
            taken += len(group)
    for name, (paths, labels) in splits.items():
        save(out, name, paths, labels)

    def field_files(part):
        for folder in sorted((field_root / part).iterdir()):
            label = classes.index(FIELD_TO_LAB[folder.name])
            for path in sorted(folder.iterdir()):
                try:
                    with Image.open(path) as image:
                        yield path, label, difference_hash(image.convert("RGB"))
                except OSError:
                    print("unreadable:", path.name)

    test = list(field_files("test"))
    seen = {h for _, _, h in test}
    pool, duplicates = [], 0
    for item in field_files("train"):
        duplicates += item[2] in seen
        if item[2] not in seen:
            seen.add(item[2])
            pool.append(item)
    print("field duplicates removed:", duplicates)
    val_mask = rng.random(len(pool)) < 0.15
    for name, items in (("field_train", [p for p, v in zip(pool, val_mask) if not v]),
                        ("field_val", [p for p, v in zip(pool, val_mask) if v]),
                        ("field_test", test)):
        save(out, name, [i[0] for i in items], [i[1] for i in items])


if __name__ == "__main__":
    main(*sys.argv[1:])
