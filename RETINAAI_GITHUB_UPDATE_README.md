# RetinaAI - GitHub Update Package

This folder contains the model files and selected evaluation results
prepared for the RetinaAI GitHub repository.

## 1. Model files

| Package file | GitHub destination |
|---|---|
| model/fundus/fundus_ensemble.keras | model/fundus/fundus_ensemble.keras |
| model/fundus/ensemble_config.json | model/fundus/ensemble_config.json |
| model/fundus/best_fundus_model.keras | model/fundus/best_fundus_model.keras |
| model/fundus/cnn2/best_cnn2.keras | model/fundus/cnn2/best_cnn2.keras |
| model/fundus/cnn3/best_cnn3.keras | model/fundus/cnn3/best_cnn3.keras |
| model/grading/best_dr_grading_lite.keras | model/grading/best_dr_grading_lite.keras |
| model/segmentation/best_lesion_unet.keras | model/segmentation/best_lesion_unet.keras |

The three individual CNN files are included because
ensemble_config.json references them.

## 2. Evaluation and reference files

| Package file | GitHub destination |
|---|---|
| results/fundus/ensemble_test_results.json | model/fundus/ensemble_test_results.json |
| results/fundus/ensemble_test_predictions.csv | model/fundus/ensemble_test_predictions.csv |
| results/fundus/FINAL_FUNDUS_VALIDATION_REPORT.csv | model/fundus/FINAL_FUNDUS_VALIDATION_REPORT.csv |
| results/fundus/FINAL_FUNDUS_VALIDATION_REPORT.txt | model/fundus/FINAL_FUNDUS_VALIDATION_REPORT.txt |
| results/grading/confusion_matrix.csv | model/grading/confusion_matrix.csv |
| results/grading/test_predictions.csv | model/grading/test_predictions.csv |
| results/grading/training_log.csv | model/grading/training_log.csv |
| results/segmentation/lesion_segmentation_v2_test.csv | model/segmentation/lesion_segmentation_v2_test.csv |

## 3. Important notes

- The grading and segmentation weights in this package are V1.
- The segmentation evaluation CSV is from V2. It must not be
  interpreted as validation of the included V1 segmentation model.
- The fundus validation report records its own evaluation limitations.
- The reported fundus results do not establish real-world clinical accuracy.
- The package contains model and evaluation files, not datasets.
- This package does not itself establish compatibility with the
  existing application code.

## 4. Package verification

The .keras files were checked for ZIP archive integrity before
this README was generated.

RetinaAI is a screening aid and is not a replacement for
professional medical diagnosis.
