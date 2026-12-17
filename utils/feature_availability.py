from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


class FeatureUnavailableError(RuntimeError):
    pass


def feature_status(
    feature: str,
    weights_path: str | os.PathLike[str] | None = None,
    metadata_path: str | os.PathLike[str] | None = None,
) -> dict[str, Any]:
    if not weights_path or not Path(weights_path).is_file():
        return {
            "available": False,
            "feature": feature,
            "message": f"{feature} is unavailable: validated model weights are not configured.",
        }
    if not metadata_path or not Path(metadata_path).is_file():
        return {
            "available": False,
            "feature": feature,
            "message": f"{feature} is unavailable: validation metadata is missing.",
        }
    try:
        metadata = json.loads(Path(metadata_path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return {
            "available": False,
            "feature": feature,
            "message": f"{feature} is unavailable: validation metadata cannot be read ({error}).",
        }
    if not isinstance(metadata, dict):
        return {
            "available": False,
            "feature": feature,
            "message": f"{feature} is unavailable: validation metadata must be a JSON object.",
        }
    validated_features = metadata.get("validated_features", [])
    if (
        metadata.get("validated") is not True
        or not isinstance(validated_features, list)
        or feature not in validated_features
    ):
        return {
            "available": False,
            "feature": feature,
            "message": f"{feature} is unavailable: the supplied artifact is not marked validated for this task.",
        }
    return {
        "available": True,
        "feature": feature,
        "message": f"{feature} validation metadata is present.",
    }


def require_feature(
    feature: str,
    weights_path: str | os.PathLike[str] | None = None,
    metadata_path: str | os.PathLike[str] | None = None,
) -> None:
    status = feature_status(feature, weights_path, metadata_path)
    if not status["available"]:
        raise FeatureUnavailableError(status["message"])
