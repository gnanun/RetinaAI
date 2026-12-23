import os
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
MODEL_DIR = PROJECT_DIR / "model"
MODEL_PATH = Path(
    os.environ.get(
        "RETINAAI_MODEL_PATH",
        str(MODEL_DIR / "final_model.keras"),
    )
).expanduser()
VERSIONED_METRICS_PATH = MODEL_DIR / f"{MODEL_PATH.stem}_metrics.json"
DEFAULT_METRICS_PATH = (
    VERSIONED_METRICS_PATH
    if VERSIONED_METRICS_PATH.is_file()
    else MODEL_DIR / "metrics.json"
)
METRICS_PATH = Path(
    os.environ.get("RETINAAI_METRICS_PATH", str(DEFAULT_METRICS_PATH))
).expanduser()
_PACKAGED_CONFUSION_MATRIX_PATH = MODEL_DIR / "grading" / "confusion_matrix.csv"
CONFUSION_MATRIX_PATH = (
    _PACKAGED_CONFUSION_MATRIX_PATH
    if _PACKAGED_CONFUSION_MATRIX_PATH.is_file()
    else MODEL_DIR / "confusion_matrix.csv"
)
MODEL_METADATA_PATH = Path(
    os.environ.get(
        "RETINAAI_MODEL_METADATA_PATH",
        str(MODEL_DIR / f"{MODEL_PATH.stem}_metadata.json"),
    )
).expanduser()
IMAGE_SIZE = (224, 224)
APP_TITLE = "RetinaAI"

DR_CLASSES = [
    "No DR", "Mild DR", "Moderate DR",
    "Severe DR", "Proliferative DR"
]

DR_DESCRIPTIONS = [
    "No visible signs of diabetic retinopathy.",
    "Small retinal abnormalities may be present.",
    "More noticeable retinal abnormalities may be present.",
    "Advanced retinal abnormalities may be present.",
    "The most advanced stage of diabetic retinopathy."
]
