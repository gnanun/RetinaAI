# RetinaAI

RetinaAI is an academic diabetic-retinopathy research prototype built with Streamlit. It is not a medical device and does not provide a diagnosis.

## Current repository audit

| Area | Present in the synced repository | Current limitation |
|---|---|---|
| Streamlit pages | Dashboard, prediction, analytics, model info, about, history | Several pages previously displayed hardcoded numbers |
| Authentication | Removed | The app runs without login or account credentials |
| DR classifier | `model/final_model.keras` (17 MB) | Framework loading and clinical validity have not been independently verified |
| Evaluation | `model/metrics.json` | No dataset/split provenance; `model/confusion_matrix.csv` is empty |
| Datasets and review slides | None found in the repository | Training and methodology verification require the promised dataset manifests and project review slides |
| Fundus-image detector | Individual CNN and ensemble weights plus evaluation artifacts are present under `model/fundus/` | Prediction is blocked until a supported adapter and validated task metadata are configured; the ensemble wrapper requires a `SoftVotingEnsemble` custom class |
| Image-quality checks | Basic blur, illumination, contrast, and field-of-view checks | Technical checks do not certify retinal origin or clinical gradability |
| V1 grading and lesion weights | `model/grading/best_dr_grading_lite.keras` and `model/segmentation/best_lesion_unet.keras` are present | The package does not provide supported inference adapters or validation metadata; the segmentation V2 evaluation is not validation of the V1 weights |
| Grad-CAM | Utility implemented for compatible TensorFlow/Keras classifiers | Requires TensorFlow and a supported model graph |
| Reports and history | PDF and user-scoped SQLite utilities | Report generation requires the listed ReportLab dependency |

## Local setup

Use Python 3.12 for TensorFlow compatibility:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Then start the app:

```powershell
streamlit run app.py
```

The model location can be overridden with `RETINAAI_MODEL_PATH`; metrics with `RETINAAI_METRICS_PATH`; and the history database with `RETINAAI_HISTORY_DB`.

## Training preparation

Training is **not started automatically** and no training run was performed for these changes. The model pipeline expects a CSV manifest with `image_path,label,patient_id` columns (or `group_id` instead of `patient_id`). Paths may be absolute or relative to the manifest directory; labels may be `0`–`4` or the supported DR grade names. Patient/group IDs are required so images from one patient stay in the same partition. At least three independent patient groups per class are required for the train/validation/test split. Training sets Python, NumPy, and TensorFlow random seeds and records the seed in model metadata; exact deterministic execution is not guaranteed across hardware and TensorFlow versions.

After supplying and verifying the datasets, explicitly call `train_dr_model()` from `utils.model_pipeline`. It creates separate splits, trains the classification head, fine-tunes the backbone, evaluates once on the held-out test split, and writes versioned model, metrics, history, and metadata artifacts. Do not use the test split for model selection.

## Tests

```powershell
py -3.12 -m unittest discover -s tests -v
```

## Medical and research limitation

Without a validated fundus-versus-non-fundus detector, the app does not run DR classification on uploaded images. Generic image-quality checks and Grad-CAM visualizations are not proof of retinal origin, lesions, or clinical correctness. Vessel and lesion analysis remain unavailable until suitable validated weights and metadata are supplied.

Generated screening PDFs embed the original and enhanced image previews and are stored locally under `reports/` for history downloads. Treat those reports as sensitive health data; do not use identifiable patient images unless storage and retention are approved for your deployment.

## Healthcare workflow expansion

The application now includes:

- SQLite-backed patient registration, search, consent, duplicate detection, and patient history.
- Patient history exports include available screening PDFs; permanent patient deletion is enabled only after downloading the current export and confirming the action.
- A patient-linked screening workflow with examination details and clinician-safe result guidance.
- Configurable grade and image-quality recommendation rules that never prescribe medicine.
- A modular seven-section PDF report separating AI output, screening interpretation, referral, and clinician review.
- Referral and follow-up data structures with no fabricated provider directory entries.
- No login is required; this local academic prototype is open to all app users.

The patient database can be moved with `RETINAAI_PATIENT_DB`.

This is not an authorized clinical system. Before unsupervised or public clinical deployment, complete an independent clinical-validation plan, security/privacy assessment, consent and retention review, role and access-control testing, DPDP compliance review, and applicable medical-device regulatory assessment.
