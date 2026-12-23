from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from utils.image_preprocessing import preprocess_image


FUNDUS_MODEL_DIR = Path(__file__).resolve().parents[1] / "model" / "fundus"
ENSEMBLE_CONFIG_PATH = FUNDUS_MODEL_DIR / "ensemble_config.json"


@lru_cache(maxsize=1)
def load_fundus_ensemble() -> tuple[list[Any], dict[str, Any]]:
    if not ENSEMBLE_CONFIG_PATH.is_file():
        raise FileNotFoundError(f"Fundus ensemble configuration not found: {ENSEMBLE_CONFIG_PATH}")

    try:
        config = json.loads(ENSEMBLE_CONFIG_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError("Unable to read fundus ensemble configuration.") from error

    if not isinstance(config, dict):
        raise ValueError("Fundus ensemble configuration must be a JSON object.")

    model_names = config.get("models")
    if not isinstance(model_names, list) or not model_names:
        raise ValueError("Fundus ensemble configuration must contain a non-empty models list.")

    try:
        from utils.model_pipeline import _tensorflow
    except ImportError as error:
        raise RuntimeError("TensorFlow is required for fundus-image detection.") from error

    tensorflow = _tensorflow()
    models = []
    for model_name in model_names:
        if not isinstance(model_name, str) or not model_name:
            raise ValueError("Fundus ensemble model names must be non-empty strings.")
        model_path = (FUNDUS_MODEL_DIR / model_name).resolve()
        if FUNDUS_MODEL_DIR.resolve() not in model_path.parents:
            raise ValueError("Fundus ensemble model paths must stay inside the fundus model directory.")
        if not model_path.is_file():
            raise FileNotFoundError(f"Fundus ensemble model not found: {model_path}")
        models.append(tensorflow.keras.models.load_model(model_path, compile=False))

    return models, config


def predict_fundus_probability(image: Image.Image) -> float:
    if not isinstance(image, Image.Image):
        raise ValueError("A decoded image is required.")

    models, config = load_fundus_ensemble()
    input_shape = config.get("input_shape")
    if (
        not isinstance(input_shape, list)
        or len(input_shape) != 3
        or any(not isinstance(value, int) or value <= 0 for value in input_shape[:2])
    ):
        raise ValueError("Fundus ensemble input_shape is invalid.")

    sample = preprocess_image(
        image,
        size=(input_shape[1], input_shape[0]),
        normalize=True,
    )[np.newaxis, ...]

    probabilities = []
    for model in models:
        output = np.asarray(model.predict(sample, verbose=0), dtype=np.float64).reshape(-1)
        if output.size != 1:
            raise ValueError("Fundus detector models must return one Fundus probability.")
        probability = float(output[0])
        if not np.isfinite(probability) or not 0 <= probability <= 1:
            raise ValueError("Fundus detector models must return probabilities between 0 and 1.")
        probabilities.append(probability)

    return float(np.mean(probabilities, dtype=np.float64))
