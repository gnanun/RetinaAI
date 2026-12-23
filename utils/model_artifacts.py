from __future__ import annotations

import csv
import json
import math
from pathlib import Path
from typing import Any

from config import (
    CONFUSION_MATRIX_PATH,
    DR_CLASSES,
    METRICS_PATH,
    MODEL_METADATA_PATH,
    MODEL_PATH,
)


def load_evaluation_metrics(path: str | Path = METRICS_PATH) -> dict[str, Any] | None:
    metrics_path = Path(path)
    if not metrics_path.is_file() or metrics_path.stat().st_size == 0:
        return None
    try:
        metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"Unable to read evaluation metrics from {metrics_path}.") from error
    if not isinstance(metrics, dict) or not metrics:
        raise ValueError(f"Evaluation metrics must be a non-empty JSON object: {metrics_path}")
    for name, value in metrics.items():
        if isinstance(value, (int, float)) and not math.isfinite(float(value)):
            raise ValueError(f"Evaluation metric {name!r} is not finite.")
    return metrics


def load_confusion_matrix(
    path: str | Path | None = None,
) -> list[list[int]] | None:
    if path is None:
        metrics = load_evaluation_metrics()
        if metrics is not None and "confusion_matrix" in metrics:
            candidate = metrics["confusion_matrix"]
            if (
                not isinstance(candidate, list)
                or len(candidate) != len(DR_CLASSES)
                or any(not isinstance(row, list) or len(row) != len(DR_CLASSES) for row in candidate)
                or any(
                    isinstance(value, bool)
                    or not isinstance(value, int)
                    or value < 0
                    for row in candidate
                    for value in row
                )
            ):
                raise ValueError("Stored confusion matrix must be a non-negative five-by-five integer array.")
            return candidate
        matrix_path = CONFUSION_MATRIX_PATH
    else:
        matrix_path = Path(path)
    if not matrix_path.is_file() or matrix_path.stat().st_size == 0:
        return None
    with matrix_path.open("r", encoding="utf-8-sig", newline="") as stream:
        rows = [[cell.strip() for cell in row] for row in csv.reader(stream)]
    rows = [row for row in rows if any(row)]
    if not rows:
        return None
    if len(rows) == len(DR_CLASSES) + 1 and len(rows[0]) == len(DR_CLASSES) + 1:
        rows = [row[1:] for row in rows[1:]]
    elif len(rows) == len(DR_CLASSES) and all(
        len(row) == len(DR_CLASSES) for row in rows
    ):
        pass
    else:
        raise ValueError(
            f"Confusion matrix must be {len(DR_CLASSES)} × {len(DR_CLASSES)}: {matrix_path}"
        )
    try:
        matrix = [[int(value) for value in row] for row in rows]
    except ValueError as error:
        raise ValueError(f"Confusion matrix contains non-integer values: {matrix_path}") from error
    if any(value < 0 for row in matrix for value in row):
        raise ValueError(f"Confusion matrix cannot contain negative counts: {matrix_path}")
    return matrix


def load_model_metadata(path: str | Path = MODEL_METADATA_PATH) -> dict[str, Any] | None:
    metadata_path = Path(path)
    if not metadata_path.is_file() or metadata_path.stat().st_size == 0:
        return None
    try:
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"Unable to read model metadata from {metadata_path}.") from error
    if not isinstance(metadata, dict):
        raise ValueError(f"Model metadata must be a JSON object: {metadata_path}")
    return metadata


def load_training_history(path: str | Path | None = None) -> dict[str, Any] | None:
    json_history_path = Path(MODEL_PATH).with_name(f"{Path(MODEL_PATH).stem}_history.json")
    csv_history_path = Path(MODEL_PATH).with_name("grading") / "training_log.csv"
    history_path = (
        Path(path)
        if path is not None
        else (
            json_history_path
            if json_history_path.is_file()
            else csv_history_path
        )
    )
    if not history_path.is_file() or history_path.stat().st_size == 0:
        return None
    if history_path.suffix.lower() == ".csv":
        with history_path.open("r", encoding="utf-8-sig", newline="") as stream:
            rows = [
                row
                for row in csv.DictReader(stream)
                if any(value.strip() for value in row.values() if isinstance(value, str))
            ]
        if not rows:
            return None
        phase_history: dict[str, list[float]] = {}
        for column in ("accuracy", "loss", "val_accuracy", "val_loss"):
            values = []
            for row in rows:
                raw_value = row.get(column)
                if raw_value is None or not raw_value.strip():
                    continue
                try:
                    value = float(raw_value)
                except ValueError as error:
                    raise ValueError(
                        f"Training history contains a non-numeric {column!r} value."
                    ) from error
                if not math.isfinite(value):
                    raise ValueError(
                        f"Training history contains a non-finite {column!r} value."
                    )
                values.append(value)
            if values:
                phase_history[column] = values
        if not phase_history:
            return None
        return {"head_training": phase_history}

    try:
        history = json.loads(history_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"Unable to read training history from {history_path}.") from error
    if not isinstance(history, dict):
        raise ValueError(f"Training history must be a JSON object: {history_path}")
    for phase in ("head_training", "fine_tuning"):
        phase_history = history.get(phase)
        if phase_history is None:
            continue
        if not isinstance(phase_history, dict):
            raise ValueError(f"Training history phase {phase!r} must be an object.")
        for metric, values in phase_history.items():
            if not isinstance(values, list) or not all(
                isinstance(value, (int, float)) and math.isfinite(float(value))
                for value in values
            ):
                raise ValueError(
                    f"Training history values for {metric!r} must be finite numeric arrays."
                )
    return history
