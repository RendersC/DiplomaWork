# Data and model

## Dataset A

Source: S. M. Faizan Ahmed et al., "Annotated intraoral image dataset for dental caries detection",
[doi:10.5281/zenodo.14827784](https://doi.org/10.5281/zenodo.14827784), licence CC BY 4.0.
Changes made: new split, both classes (ids 0 and 1) mapped to one class `caries`. Photos are not stored in Git.

```
python ml/dataset_a.py build "Benchmarking Dataset.zip" data/a   # YOLO folders + data.yaml
python -m pytest ml
```

### Why the published split is not used

The published split was made per image. Of the 440 patients (identified by the code in the file
name) who have photos in the published test part, all 440 also have photos in the train part. A
model can therefore recognise a mouth it has already seen, and results on that split, including
the published mAP@0.5 of 0.841, are likely to be optimistic. Our split keeps every patient in one part.

### Frozen split `splits/dataset_a_v1.csv` (seed 2026)

| Split | Images | With caries | Groups |
|---|---|---|---|
| train | 4,393 | 1,514 (34.5%) | 861 |
| val | 934 | 319 (34.2%) | 184 |
| test | 938 | 331 (35.3%) | 184 |

The test part is used only for the final evaluation, never for choosing a model or a threshold.
The manifest is not regenerated; a different split needs a new version of the file.

### Limitations

- 760 photos have no patient code, only a timestamp. They are grouped into 107 sessions (a pause
  over 10 minutes starts a new session). 7 of these sessions are within 10 minutes of a photo
  with a patient code, so a small overlap between parts cannot be excluded.
- The archive has 6,266 images, while the paper reports 6,313. One more is skipped because its
  name has neither a patient code nor a timestamp.
- Images without a label file (or with an empty one) are treated as images without caries. The
  archive does not state this explicitly; a sample should be checked by eye.
- Some labels have boxes outside the image (2 of the 232 label files in the published test part,
  8 of 690 boxes). These photos are excluded when the dataset is built and are listed in
  `excluded.csv` in the output folder, so the final counts are slightly lower than in the table.

## Training

Open [notebooks/train_colab.ipynb](notebooks/train_colab.ipynb)
([in Colab](https://colab.research.google.com/github/RendersC/DiplomaWork/blob/main/ml/notebooks/train_colab.ipynb))
with a T4 GPU. It downloads the dataset, trains `yolo11s` with the configuration in
[train.py](train.py), evaluates the exported ONNX model on the validation split and saves the
weights and `metrics_val.json` to Google Drive. Weights are not stored in Git.

### First model, 26.12.2026 (validation split only)

`yolo11s`, 640 px, 60 epochs, continued from checkpoints after Colab disconnects. File `best.onnx`, 37.9 MB,
version `sha256:3d1fb3326d2b`. 931 photos, 1,001 labelled boxes, IoU 0.5.

| Metric | Value |
|---|---|
| mAP@0.5 | 0.900 |
| mAP@0.5:0.95 | 0.711 |

| Confidence threshold | Precision | Recall |
|---|---|---|
| 0.10 | 0.647 | 0.961 |
| **0.18 (highest F2, 0.883)** | **0.709** | **0.940** |
| 0.25 | 0.741 | 0.923 |
| 0.40 | 0.793 | 0.872 |
| 0.50 | 0.826 | 0.835 |

**Limitation: the angle of the photo.** Caries is labelled mostly on photos of the chewing surfaces:

| View | Train: photos with caries | Validation: photos with caries |
|---|---|---|
| lower jaw | 777 of 874 | 167 of 188 |
| upper jaw | 575 of 878 | 120 of 187 |
| right side | 73 of 880 | 16 of 186 |
| left side | 65 of 876 | 8 of 186 |
| front | 24 of 885 | 8 of 187 |

(Counts of the manifest, before the exclusion of photos with invalid boxes.) The total mAP says little about front and side
photos. On `prototype/assets/sample-teeth.jpg`, a front photo with visible cavities, the model finds nothing (highest
confidence 0.05). Found by Файзрахман Ә.Қ. in the review of #17.

Metrics for each view at the threshold 0.18, IoU 0.5 ([metrics_val_views.json](metrics_val_views.json), made by
`eval_views.py` with the detector code of the inference service):

| View | Photos | Labelled boxes | Correct / found | Precision | Recall | Photos without caries but with findings |
|---|---|---|---|---|---|---|
| lower jaw | 188 | 580 | 554 / 728 | 0.761 | 0.955 | 14 of 21 |
| upper jaw | 187 | 387 | 362 / 546 | 0.663 | 0.935 | 33 of 67 |
| right side | 185 | 19 | 14 / 23 | 0.609 | 0.737 | 5 of 170 |
| left side | 185 | 8 | 5 / 24 | 0.208 | 0.625 | 14 of 178 |
| front | 186 | 7 | 4 / 7 | 0.571 | 0.571 | 3 of 179 |
| **total** | 931 | 1,001 | 939 / 1,328 | 0.707 | 0.938 | 69 of 615 |

- 97% of the labelled boxes are on upper and lower jaw photos. Front and side photos have 34 boxes in total, so their
  numbers are too uncertain for a conclusion.
- On upper and lower jaw photos without caries the model often reports a finding (47 of 88 photos): the price of the low
  threshold.
- The total differs slightly from the Ultralytics result (0.709 / 0.940), because the image preparation is not identical.

The threshold is **0.18**, chosen by the highest F2 as planned in docs/09 §9.3: about 3 of 10 marked regions are
false alarms, and 6 of 100 labelled regions are missed. These numbers were also used to choose the
model and the threshold, so they are optimistic. The test split has not been used yet (DIP-35).
