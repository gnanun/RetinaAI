from __future__ import annotations

from pathlib import Path
from typing import Any

from PIL import Image

from utils.feature_availability import FeatureUnavailableError, feature_status


STRUCTURE_MODEL_PATH = Path(__file__).resolve().parents[1] / "model" / "retinal_structures.keras"
STRUCTURE_METADATA_PATH = (
    Path(__file__).resolve().parents[1] / "model" / "retinal_structures_metadata.json"
)


def retinal_structure_status() -> dict[str, Any]:
    status = feature_status(
        "retinal_structures",
        STRUCTURE_MODEL_PATH,
        STRUCTURE_METADATA_PATH,
    )
    if status["available"]:
        return {
            "available": False,
            "feature": "retinal_structures",
            "message": "Retinal-structure inference is unavailable: no supported inference adapter is configured.",
        }
    return status


def _unavailable() -> None:
    status = retinal_structure_status()
    if not status["available"]:
        raise FeatureUnavailableError(status["message"])
    raise FeatureUnavailableError(
        "Retinal-structure inference is not implemented for the supplied model format."
    )


def detect_optic_disc(image: Image.Image) -> dict[str, Any]:
    _unavailable()


def detect_fovea(image: Image.Image) -> dict[str, Any]:
    _unavailable()


def segment_vessels(image: Image.Image) -> dict[str, Any]:
    _unavailable()


def analyze_vessel_structure(vessel_mask: Any) -> dict[str, Any]:
    _unavailable()


def visualize_retinal_structures(
    image: Image.Image,
    structures: dict[str, Any] | None = None,
) -> Image.Image:
    _unavailable()
