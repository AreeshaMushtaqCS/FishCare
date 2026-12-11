# FishCare – Fish Disease Prediction with Traditional Machine Learning

A semester project (BSCS): classify fish pictures into 11 conditions using **traditional machine learning**
(hand-made colour, texture and shape features + Gradient Boosting), with a small Flask web app.

> \*\*Student prototype, not a diagnostic tool.\*\* The model has only been tested on photos from its own
> training datasets and does not work reliably on pictures from other sources (see \*Results\*).

## What the model knows

Aeromoniasis · Bacterial Gill Disease · Bacterial Red Disease · Branchitis · EUS (Epizootic Ulcerative
Syndrome) · Fungal Disease (Saprolegniasis) · Healthy · Keratitis · Lymphocystis · Parasitic Disease ·
Viral White Tail Disease

White Spot, Black Spot and Red Spot were planned, but no usable labelled data was found for them yet.

## Data

|Step|Number|
|-|-|
|Images scanned in 6 downloaded datasets|14,665 (4 sources used)|
|Images in the final clean dataset|9,707|
|Different photos after grouping copies|about 2,774|

Many source images are augmented copies of the same photo, so train and test sets are split **by photo group**
(never a photo on both sides). The datasets themselves are **not** included in this repository.

## Results

Measured on 551 held-out photo groups (train-only model, photo-weighted):

|Measure|Value|
|-|-|
|Accuracy|0.82|
|Macro-F1|0.78 (95% range 0.73 – 0.82)|

Weakest classes: Keratitis (F1 0.44) and Branchitis (F1 0.66) – few independent photos.

**Limitation (important):** for the classes that two datasets share (Bacterial Gill, Bacterial Red, Healthy),
a model trained on one dataset and tested on the other scored macro-F1 0.34 and 0.18 (chance is 0.33).
Normalising brightness, contrast and sharpness did not fix this. The model should be treated as a prototype
until more varied photos are collected.

## Pipeline (run the scripts in `src/` in this order)

|Script|Purpose|
|-|-|
|`stage1\_inspect\_datasets.py`, `stage1b\_deep\_inspect.py`|read-only inspection of the downloaded datasets|
|`stage2a\_build\_inventory.py` (+ `stage2a\_sample\_preview.py`)|one table of all images + editable label mapping (`config/label\_mapping.csv`)|
|`stage2b\_apply\_mapping.py`|apply the mapping, group copies, find exact duplicates|
|`stage2c\_build\_clean\_dataset.py`|build the clean dataset folder|
|`stage2d\_similarity\_groups.py`, `stage2e\_finalize\_manifest.py`|picture-similarity groups, final manifest|
|`stage3\_extract\_features.py`|1,851 features per image (colour, texture, HOG)|
|`stage4\_train\_models.py`|group-aware split, 5 models compared by cross-validation|
|`stage4b\_extract\_features\_v2.py`, `stage4b\_compare\_variants.py`|robustness experiment (no variant helped)|
|`stage5\_evaluate.py`|test-set evaluation, confusion matrix, dataset-to-dataset test|
|`stage6a\_finalize\_model.py`, `stage6b\_add\_unusual\_check.py`|final model + "unusual picture" check|
|`fishcare\_predict.py`|prediction module (also usable from the command line)|

Reports of every stage are in `reports/`.

## Run the web app

```
python -m pip install -r requirements.txt
python webapp/app.py
```

Open http://127.0.0.1:5000. The app needs `models/fishcare\_final.joblib`, `models/fishcare\_final\_info.json`
and `models/fishcare\_ood.joblib`. Model files only load with the same scikit-learn version they were saved
with (see `requirements.txt`). Scan history is stored locally in `webapp/instance/` (not part of the repository).

## Datasets and credits

Add the exact source and licence of every dataset you used before publishing:

* MatsyaDx-BD: An image dataset of freshwater fish diseases from aquaculture farms in Bangladesh
(Mendeley Data, https://data.mendeley.com/datasets/sxkynv9t7n/2) – licence: **\[check on the dataset page]**
* "Freshwater Fish Disease Aquaculture in South Asia" – source and licence: **\[add]**
* Roboflow Universe "fish disease" project (workspace `amasj`; the exported file states CC BY 4.0) –
URL: **\[add]**
* Roboflow "fishdisease multiclass" project – URL and licence: **\[add]**

Not used: a shrimp dataset (different animal) and a Roboflow set without labels.
The four illustrations in the condition library are AI-generated and are not training data.

## Author

**Areesha Mushtaq** – BSCS, **University of engineering and technology / Machine Learning / 2026**

