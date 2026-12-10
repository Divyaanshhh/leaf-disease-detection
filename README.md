# LeafScope: Leaf Disease Detection That Works Outside the Lab

[![CI](../../actions/workflows/ci.yml/badge.svg)](../../actions/workflows/ci.yml)

Most leaf disease models are trained and tested on clean lab photos, then fall apart on real farm photos. This project measures that gap and shrinks it, and the app says **"not sure"** instead of guessing.

**Stack:** Python, PyTorch, timm (MobileNetV3), Grad-CAM, Streamlit, Altair

![Diagnosis](docs/diagnosis.png)

## The key finding
Both models are tested on photos they never saw: 1,460 lab photos and 236 real-world photos.

| Model | Lab photos | Real-world photos |
|---|---|---|
| Trained on lab photos only | 98.1% | **22.5%** |
| Adapted with real photos (served) | 97.5% | **54.2%** |

- A model scoring about 98% on lab data can fail on field photos (22.5%, 95% interval 18% to 28%).
- Adapting with real photos and stronger augmentation raised real-world accuracy to 54.2% (95% interval 48% to 61%), with almost no loss on lab photos.
- With a "not sure" cut-off, the app answers 55% of real-world photos and is right 72% of the time when it answers.
- The real-world test set is small, so treat these as indicative, not precise.

## Features
| Page | What it does |
|---|---|
| Diagnose | Upload or take a photo, get a calibrated diagnosis, a Grad-CAM heatmap and care advice, in English or Hindi |
| Batch scan | Scan up to 30 photos at once and download a CSV |
| Scouting log | Keep a record of checks with plot names, a summary chart, CSV export and a printable report |
| Disease guide | Searchable guide: cause, symptoms and spread for every supported condition |
| Reliability | Lab vs real-world results, accuracy per condition, most common mix-ups |
| Supported plants | Exactly which crops and conditions the model knows |

Other details:
- **"Not sure" instead of guessing**, using calibrated confidence and a cut-off set on validation photos.
- **Crop filter:** if the user picks the crop, predictions are limited to that crop's conditions.
- **Flip averaging** (3 views) at prediction time.
- Hindi covers the main interface and care advice; the disease guide is English only.

![Batch scan](docs/batch.png)

## Does choosing the crop help?
Settings were chosen on validation photos and reported on the 236 unseen real-world test photos.

| Mode | Accuracy | Answers | Right when it answers |
|---|---|---|---|
| Auto-detect | 54.2% | 55% | 72.1% |
| Auto-detect + flip averaging | 55.9% | 58% | 73.9% |
| Crop chosen | 73.7% | 89% | 77.7% |
| **Crop chosen + flip averaging (default)** | **74.2%** | 94% | 77.0% |

Knowing the crop is the big gain (about 20 points). Flip averaging adds about 2 points, which is within the noise of a test set this small. The weakest conditions are tomato mosaic virus, tomato bacterial spot and tomato leaf mold (10 to 17% accuracy); the most common mix-ups are corn northern leaf blight versus gray leaf spot and bell pepper versus tomato bacterial spot.

## Method
1. **Data:** PlantVillage (lab, 38 classes) and PlantDoc (real-world, 27 matching classes). 12,369 lab photos for training, 1,562 for validation and 1,460 for testing.
2. **Group-aware split:** PlantVillage has several photos of the same leaf, so photos of one leaf stay on the same side of the split to avoid inflated scores.
3. **Duplicates removed:** 52 near-identical PlantDoc training photos that matched test photos were dropped.
4. **Model:** MobileNetV3-Large, ImageNet-pretrained, fine-tuned end to end on CPU.
5. **Augmentation:** random crop, flips, rotation, colour jitter, blur.
6. **Adaptation:** continue training on real-world photos mixed with some lab photos.
7. **Uncertainty:** temperature scaling and a confidence cut-off set on held-out real-world validation photos only.

## Run it
Python 3.13 recommended.
```bash
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
streamlit run streamlit_app.py       # trained model is included
python -m pytest
```
Try the photos in `sample_images/`. To retrain, download both datasets (about 7 GB) and run:
```bash
python -m src.data <PlantVillage repo> <PlantDoc repo> <cache dir>
python -m src.train <cache dir> <ImageNet MobileNetV3 weights .pth>
python -m src.evaluate <cache dir>     # writes models/eval.json (crop filter, per-class results)
```

## Limitations
- Covers 38 classes of 14 crops. Other plants and non-leaf images may be misread, although the "not sure" rule catches many.
- PlantDoc has no spider mite photos, so that class is only tested in the lab.
- 54% real-world accuracy (74% when the crop is chosen) is not good enough to replace an expert.
- The scouting log lives in the browser session and is not saved to disk.
- Grad-CAM shows what influenced the model, not proof that it found the real cause.
- Trained on CPU for a few epochs; a GPU and more field data would likely improve results.

## Data and credits
- PlantVillage: Hughes and Salathé (2015); copy used from [spMohanty/PlantVillage-Dataset](https://github.com/spMohanty/PlantVillage-Dataset).
- PlantDoc: Singh et al. (2020), [pratikkayal/PlantDoc-Dataset](https://github.com/pratikkayal/PlantDoc-Dataset), CC BY 4.0. The sample photos come from it.
- Pretrained weights: timm `mobilenetv3_large_100`.

## License
Code is MIT licensed (see `LICENSE`). Datasets and sample images keep their own licences, listed above.
