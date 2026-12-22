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
([in Colab](https://colab.research.google.com/github/RendersC/DiplomaWork/blob/DIP-16-yolo-baseline/ml/notebooks/train_colab.ipynb))
with a T4 GPU. It downloads the dataset, trains `yolo11s` with the configuration in
[train.py](train.py), evaluates the exported ONNX model on the validation split and saves the
weights and `metrics_val.json` to Google Drive. Weights are not stored in Git.
