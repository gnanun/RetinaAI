from __future__ import annotations

from pathlib import Path
from typing import Any

from PIL import Image

from utils.feature_availability import FeatureUnavailableError, feature_status


LESION_MODEL_PATH = Path(__file__).resolve().parents[1] / "model" / "lesion_detector.keras"
LESION_METADATA_PATH = (
    Path(__file__).resolve().parents[1] / "model" / "lesion_detector_metadata.json"
)


def lesion_detection_status() -> dict[str, Any]:
    status = feature_status(
        "lesion_detection",
        LESION_MODEL_PATH,
        LESION_METADATA_PATH,
    )
    if status["available"]:
        return {
            "available": False,
            "feature": "lesion_detection",
            "message": "Lesion inference is unavailable: no supported inference adapter is configured.",
        }
    return status


def _unavailable() -> None:
    status = lesion_detection_status()
    if not status["available"]:
        raise FeatureUnavailableError(status["message"])
    raise FeatureUnavailableError(
        "Lesion inference is not implemented for the supplied model format."
    )


def detect_microaneurysms(image: Image.Image) -> dict[str, Any]:
    _unavailable()


def detect_hemorrhages(image: Image.Image) -> dict[str, Any]:
    _unavailable()


def detect_exudates(image: Image.Image) -> dict[str, Any]:
    _unavailable()


def detect_cotton_wool_spots(image: Image.Image) -> dict[str, Any]:
    _unavailable()


def localize_lesions(image: Image.Image) -> dict[str, Any]:
    _unavailable()


def generate_lesion_summary(lesions: dict[str, Any] | None = None) -> str:
    _unavailable()
