from __future__ import annotations

import csv
import json
import math
import os
import uuid
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Sequence

import numpy as np
from PIL import Image

from config import DR_CLASSES, IMAGE_SIZE, MODEL_PATH
from utils.image_validation import validate_image_dimensions


_CLASS_ALIASES = {
    "no dr": 0,
    "mild dr": 1,
    "mild npdr": 1,
    "moderate dr": 2,
    "moderate npdr": 2,
    "severe dr": 3,
    "severe npdr": 3,
    "proliferative dr": 4,
    "proliferative diabetic retinopathy": 4,
    "pdr": 4,
}


def _tensorflow():
    try:
        import tensorflow as tf
    except ImportError as error:
        raise RuntimeError(
            "TensorFlow is required for model building, training, loading, or inference."
        ) from error
    return tf


def verify_labels(labels: Iterable[Any]) -> np.ndarray:
    parsed = []
    for label in labels:
        if isinstance(label, str):
            normalized = label.strip().lower()
            if normalized in _CLASS_ALIASES:
                parsed.append(_CLASS_ALIASES[normalized])
                continue
            try:
                label = int(normalized)
            except ValueError as error:
                raise ValueError(f"Unknown diabetic-retinopathy label: {label!r}") from error
        if isinstance(label, bool) or not isinstance(label, (int, np.integer)):
            raise ValueError(f"Invalid diabetic-retinopathy label: {label!r}")
        if not 0 <= int(label) < len(DR_CLASSES):
            raise ValueError(f"Label must be between 0 and {len(DR_CLASSES) - 1}: {label!r}")
        parsed.append(int(label))
    if not parsed:
        raise ValueError("The dataset contains no labels.")
    return np.asarray(parsed, dtype=np.int64)


def load_dataset(
    manifest_path: str | os.PathLike[str],
    image_root: str | os.PathLike[str] | None = None,
    image_column: str = "image_path",
    label_column: str = "label",
    group_column: str = "patient_id",
) -> list[dict[str, Any]]:
    manifest = Path(manifest_path)
    if not manifest.is_file():
        raise FileNotFoundError(f"Dataset manifest not found: {manifest}")
    root = Path(image_root) if image_root is not None else manifest.parent

    records = []
    with manifest.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or image_column not in reader.fieldnames or label_column not in reader.fieldnames:
            raise ValueError(
                f"Manifest must contain '{image_column}' and '{label_column}' columns."
            )
        available_group_column = (
            group_column
            if group_column in reader.fieldnames
            else "group_id" if "group_id" in reader.fieldnames else None
        )
        if available_group_column is None:
            raise ValueError(
                f"Manifest must contain '{group_column}' or 'group_id' so patient "
                "images can remain in one data split."
            )
        for line_number, row in enumerate(reader, start=2):
            relative_path = (row.get(image_column) or "").strip()
            if not relative_path:
                raise ValueError(f"Missing image path on manifest line {line_number}.")
            image_path = Path(relative_path)
            if not image_path.is_absolute():
                image_path = root / image_path
            if not image_path.is_file():
                raise FileNotFoundError(
                    f"Image from manifest line {line_number} not found: {image_path}"
                )
            try:
                with Image.open(image_path) as image:
                    validate_image_dimensions(image)
                    image.verify()
            except (OSError, ValueError) as error:
                raise ValueError(
                    f"Invalid image on manifest line {line_number}: {image_path} ({error})"
                ) from error
            label = verify_labels([row.get(label_column, "")])[0]
            group_id = (
                (row.get(available_group_column) or "").strip()
                if available_group_column
                else ""
            )
            if available_group_column and not group_id:
                raise ValueError(
                    f"Missing patient/group ID on manifest line {line_number}."
                )
            records.append(
                {
                    "image_path": str(image_path),
                    "label": int(label),
                    "group_id": group_id,
                }
            )

    if not records:
        raise ValueError("Dataset manifest contains no image records.")
    verify_labels(record["label"] for record in records)
    return records


def create_train_validation_split(
    records: Sequence[dict[str, Any]],
    validation_size: float = 0.15,
    test_size: float = 0.15,
    random_state: int = 42,
) -> dict[str, list[dict[str, Any]]]:
    if not 0 < validation_size < 1 or not 0 < test_size < 1:
        raise ValueError("Validation and test proportions must be between 0 and 1.")
    if validation_size + test_size >= 1:
        raise ValueError("Validation and test proportions must sum to less than 1.")
    labels = verify_labels(record["label"] for record in records)
    if len(labels) != len(records):
        raise ValueError("Every record must have exactly one valid label.")

    rng = np.random.default_rng(random_state)
    splits = {"train": [], "validation": [], "test": []}
    missing_labels = sorted(set(range(len(DR_CLASSES))) - set(labels.tolist()))
    if missing_labels:
        missing_names = ", ".join(DR_CLASSES[index] for index in missing_labels)
        raise ValueError(f"Dataset is missing required DR classes: {missing_names}.")

    grouped_records: dict[str, list[dict[str, Any]]] = {}
    seen_paths = set()
    for record in records:
        image_path = str(Path(record["image_path"]).resolve())
        if image_path in seen_paths:
            raise ValueError(f"Duplicate image path found in dataset manifest: {image_path}")
        seen_paths.add(image_path)
        raw_group_id = record.get("group_id")
        if raw_group_id is None or not str(raw_group_id).strip():
            raise ValueError(
                "Every dataset record must include a patient/group ID to prevent leakage."
            )
        group_id = str(raw_group_id).strip()
        grouped_records.setdefault(group_id, []).append(record)

    groups_per_class = {
        label: {
            group_id
            for group_id, group in grouped_records.items()
            if any(int(record["label"]) == label for record in group)
        }
        for label in range(len(DR_CLASSES))
    }
    for label, groups in groups_per_class.items():
        if len(groups) < 3:
            raise ValueError(
                f"Class {DR_CLASSES[label]} needs at least 3 independent groups "
                "to create train, validation, and test splits."
            )

    split_names = ("train", "validation", "test")
    proportions = {
        "train": 1 - validation_size - test_size,
        "validation": validation_size,
        "test": test_size,
    }
    class_totals = np.bincount(labels, minlength=len(DR_CLASSES))
    class_targets = {
        split_name: class_totals * proportion
        for split_name, proportion in proportions.items()
    }
    size_targets = {
        split_name: len(records) * proportion
        for split_name, proportion in proportions.items()
    }
    group_ids = list(grouped_records)
    rng.shuffle(group_ids)
    group_ids.sort(key=lambda group_id: len(grouped_records[group_id]), reverse=True)
    assigned_counts = {
        split_name: np.zeros(len(DR_CLASSES), dtype=np.float64)
        for split_name in split_names
    }
    assigned_sizes = {split_name: 0 for split_name in split_names}
    for group_id in group_ids:
        group_records = grouped_records[group_id]
        group_counts = np.bincount(
            [int(record["label"]) for record in group_records],
            minlength=len(DR_CLASSES),
        )
        choices = []
        for split_name in split_names:
            score = 0.0
            for candidate in split_names:
                counts = assigned_counts[candidate]
                size = assigned_sizes[candidate]
                if candidate == split_name:
                    counts = counts + group_counts
                    size += len(group_records)
                normalized_class_error = (
                    (counts - class_targets[candidate])
                    / np.maximum(class_targets[candidate], 1.0)
                )
                normalized_size_error = (
                    (size - size_targets[candidate])
                    / max(size_targets[candidate], 1.0)
                )
                score += float(np.square(normalized_class_error).sum())
                score += 0.1 * normalized_size_error**2
            choices.append(score)
        selected_split = split_names[int(np.argmin(choices))]
        splits[selected_split].extend(group_records)
        assigned_counts[selected_split] += group_counts
        assigned_sizes[selected_split] += len(group_records)

    for split in splits.values():
        rng.shuffle(split)
    for split_name, split in splits.items():
        split_labels = {int(record["label"]) for record in split}
        if split_labels != set(range(len(DR_CLASSES))):
            raise ValueError(
                f"Group-aware split left a class out of the {split_name} partition; "
                "add more independent patient groups before training."
            )
    return splits


def calculate_class_weights(labels: Iterable[Any]) -> dict[int, float]:
    values = verify_labels(labels)
    counts = Counter(int(label) for label in values)
    total = len(values)
    return {
        label: total / (len(counts) * count)
        for label, count in sorted(counts.items())
    }


def build_dr_model(
    input_size: tuple[int, int] = IMAGE_SIZE,
    backbone_weights: str | None = "imagenet",
    dropout: float = 0.4,
    learning_rate: float = 1e-4,
    fine_tune: bool = False,
):
    tf = _tensorflow()
    if not 0 <= dropout < 1:
        raise ValueError("Dropout must be in the range [0, 1).")
    if len(input_size) != 2 or any(dimension <= 0 for dimension in input_size):
        raise ValueError("Input image dimensions must be positive.")
    if learning_rate <= 0 or not math.isfinite(learning_rate):
        raise ValueError("Learning rate must be a finite positive number.")
    backbone = tf.keras.applications.EfficientNetB0(
        include_top=False,
        weights=backbone_weights,
        input_shape=(*input_size, 3),
    )
    backbone.trainable = fine_tune
    inputs = tf.keras.Input(shape=(*input_size, 3), name="retinal_image")
    augmentation = tf.keras.Sequential(
        [
            tf.keras.layers.RandomFlip("horizontal"),
            tf.keras.layers.RandomRotation(0.08, fill_mode="reflect"),
            tf.keras.layers.RandomZoom(0.1, fill_mode="reflect"),
        ],
        name="augmentation",
    )
    features = backbone(augmentation(inputs), training=False)
    features = tf.keras.layers.GlobalAveragePooling2D(
        name="global_average_pooling2d"
    )(features)
    features = tf.keras.layers.Dropout(dropout, name="dropout")(features)
    outputs = tf.keras.layers.Dense(
        len(DR_CLASSES),
        activation="softmax",
        name="predictions",
    )(features)
    model = tf.keras.Model(inputs, outputs, name="retinaai_efficientnetb0")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=learning_rate),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


def _make_dataset(
    records: Sequence[dict[str, Any]],
    batch_size: int,
    training: bool,
):
    tf = _tensorflow()
    paths = [record["image_path"] for record in records]
    labels = verify_labels(record["label"] for record in records)
    dataset = tf.data.Dataset.from_tensor_slices((paths, labels))

    def decode_and_resize(path, label):
        contents = tf.io.read_file(path)
        image = tf.io.decode_image(contents, channels=3, expand_animations=False)
        image.set_shape([None, None, 3])
        image = tf.image.resize_with_pad(image, IMAGE_SIZE[0], IMAGE_SIZE[1])
        return tf.cast(image, tf.float32), label

    dataset = dataset.map(decode_and_resize, num_parallel_calls=tf.data.AUTOTUNE)
    if training:
        dataset = dataset.shuffle(min(len(records), 4096), reshuffle_each_iteration=True)
    return dataset.batch(batch_size).prefetch(tf.data.AUTOTUNE)


def fine_tune_model(
    model: Any,
    train_dataset: Any,
    validation_dataset: Any,
    class_weights: dict[int, float],
    epochs: int = 10,
    learning_rate: float = 1e-5,
    unfreeze_last_layers: int = 30,
    checkpoint_path: str | os.PathLike[str] | None = None,
):
    tf = _tensorflow()
    if (
        epochs <= 0
        or unfreeze_last_layers <= 0
        or learning_rate <= 0
        or not math.isfinite(learning_rate)
    ):
        raise ValueError(
            "Fine-tuning epochs, learning rate, and unfrozen layer count must be positive."
        )
    backbone = next(
        (
            layer
            for layer in model.layers
            if isinstance(layer, tf.keras.Model)
            and any(
                isinstance(
                    child,
                    (tf.keras.layers.Conv2D, tf.keras.layers.DepthwiseConv2D),
                )
                for child in layer.layers
            )
        ),
        None,
    )
    if backbone is None:
        raise ValueError("Expected an EfficientNet backbone in the supplied model.")
    backbone.trainable = True
    for layer in backbone.layers[:-unfreeze_last_layers]:
        layer.trainable = False
    for layer in backbone.layers:
        if isinstance(layer, tf.keras.layers.BatchNormalization):
            layer.trainable = False

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=learning_rate),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    callbacks = [
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss", patience=3, restore_best_weights=True
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss", factor=0.2, patience=2, min_lr=1e-7
        ),
    ]
    if checkpoint_path is not None:
        callbacks.insert(
            0,
            tf.keras.callbacks.ModelCheckpoint(
                filepath=checkpoint_path,
                monitor="val_loss",
                save_best_only=True,
            ),
        )
    return model.fit(
        train_dataset,
        validation_data=validation_dataset,
        epochs=epochs,
        class_weight=class_weights,
        callbacks=callbacks,
    )


def train_dr_model(
    manifest_path: str | os.PathLike[str],
    image_root: str | os.PathLike[str] | None = None,
    output_dir: str | os.PathLike[str] = Path(MODEL_PATH).parent,
    epochs: int = 20,
    batch_size: int = 16,
    random_state: int = 42,
) -> dict[str, Any]:
    """Train only when explicitly called; this function is not run by the app."""
    if epochs <= 0 or batch_size <= 0:
        raise ValueError("Training epochs and batch size must be positive.")
    tf = _tensorflow()
    records = load_dataset(manifest_path, image_root=image_root)
    if isinstance(random_state, bool) or not isinstance(random_state, (int, np.integer)):
        raise ValueError("Training random state must be an integer.")
    random_state = int(random_state)
    tf.keras.utils.set_random_seed(random_state)
    splits = create_train_validation_split(records, random_state=random_state)
    train_dataset = _make_dataset(splits["train"], batch_size, training=True)
    validation_dataset = _make_dataset(splits["validation"], batch_size, training=False)
    test_dataset = _make_dataset(splits["test"], batch_size, training=False)
    class_weights = calculate_class_weights(
        record["label"] for record in splits["train"]
    )

    model = build_dr_model()
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    version = (
        datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        + "_"
        + uuid.uuid4().hex[:8]
    )
    model_path = destination / f"retinaai_{version}.keras"
    head_epochs = max(1, epochs // 2)
    callbacks = [
        tf.keras.callbacks.ModelCheckpoint(
            filepath=model_path,
            monitor="val_loss",
            save_best_only=True,
        ),
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss", patience=5, restore_best_weights=True
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss", factor=0.2, patience=3, min_lr=1e-7
        ),
    ]
    history = model.fit(
        train_dataset,
        validation_data=validation_dataset,
        epochs=head_epochs,
        class_weight=class_weights,
        callbacks=callbacks,
    )
    fine_tuning_history = None
    fine_tuning_epochs = epochs - head_epochs
    if fine_tuning_epochs:
        fine_tuning_history = fine_tune_model(
            model,
            train_dataset,
            validation_dataset,
            class_weights,
            epochs=fine_tuning_epochs,
            checkpoint_path=model_path,
        )
    best_model = load_model(model_path)
    validation_probabilities, validation_labels = _collect_dataset_predictions(
        best_model,
        validation_dataset,
    )
    calibration_temperature = calibrate_predictions(
        validation_probabilities,
        validation_labels,
    )
    metrics = evaluate_model(
        best_model,
        test_dataset,
        temperature=calibration_temperature,
    )
    metrics["calibration_temperature"] = calibration_temperature
    metadata = {
        "version": version,
        "training_date": datetime.now(timezone.utc).isoformat(),
        "random_state": random_state,
        "architecture": "EfficientNetB0",
        "input_size": list(IMAGE_SIZE),
        "classes": DR_CLASSES,
        "training_manifest": Path(manifest_path).name,
        "dataset": Path(manifest_path).name,
        "split_sizes": {name: len(split) for name, split in splits.items()},
        "class_distribution": {
            DR_CLASSES[label]: count
            for label, count in sorted(
                Counter(int(record["label"]) for record in records).items()
            )
        },
        "evaluation_split": "held-out test",
        "evaluated_at": metrics["evaluated_at"],
        "calibration_temperature": calibration_temperature,
        "preprocessing": {
            "resize": "aspect-preserving resize with padding",
            "pixel_range": "0-255",
            "augmentation": "model-internal; active during training only",
        },
        "training_config": {
            "optimizer": "Adam",
            "initial_learning_rate": 1e-4,
            "fine_tuning_learning_rate": 1e-5,
            "batch_size": batch_size,
            "epochs_requested": epochs,
            "dropout": 0.4,
            "loss": "sparse_categorical_crossentropy",
            "class_weighting": "balanced",
            "augmentation": ["horizontal_flip", "rotation", "zoom"],
        },
    }
    save_model(best_model, model_path, metadata=metadata)
    metrics["model_version"] = version
    metrics["dataset"] = str(Path(manifest_path).name)
    metrics["split"] = "held-out test"
    metrics_path = model_path.with_name(f"{model_path.stem}_metrics.json")
    save_metrics(metrics, metrics_path)
    training_history = {
        "head_training": history.history,
        "fine_tuning": fine_tuning_history.history if fine_tuning_history else None,
    }
    history_path = model_path.with_name(f"{model_path.stem}_history.json")
    save_metrics(training_history, history_path)
    return {
        "model_path": str(model_path),
        "metrics_path": str(metrics_path),
        "history_path": str(history_path),
        "history": training_history,
        "metrics": metrics,
        "splits": {name: len(split) for name, split in splits.items()},
    }


def save_model(model: Any, path: str | os.PathLike[str], metadata: dict[str, Any] | None = None) -> Path:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    model.save(destination)
    if metadata is not None:
        metadata_path = destination.with_name(f"{destination.stem}_metadata.json")
        temporary_path = metadata_path.with_suffix(".json.tmp")
        temporary_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
        os.replace(temporary_path, metadata_path)
    return destination


def load_model(path: str | os.PathLike[str] = MODEL_PATH):
    model_path = Path(path)
    if not model_path.is_file():
        raise FileNotFoundError(f"Model file not found: {model_path}")
    return _tensorflow().keras.models.load_model(model_path)


def apply_temperature_calibration(
    probabilities: Sequence[float] | np.ndarray,
    temperature: float,
) -> np.ndarray:
    values = np.asarray(probabilities, dtype=np.float64)
    if values.ndim != 1 or not np.isfinite(values).all() or np.any(values < 0):
        raise ValueError("Probabilities must be a finite one-dimensional non-negative array.")
    if temperature <= 0 or not math.isfinite(temperature):
        raise ValueError("Temperature must be a finite positive number.")
    total = values.sum()
    if total <= 0:
        raise ValueError("Probabilities must have a positive sum.")
    values = values / total
    logits = np.log(np.clip(values, 1e-12, 1.0)) / temperature
    logits -= logits.max()
    calibrated = np.exp(logits)
    return calibrated / calibrated.sum()


def calibrate_predictions(
    probabilities: Sequence[Sequence[float]] | np.ndarray,
    labels: Iterable[Any],
) -> float:
    values = np.asarray(probabilities, dtype=np.float64)
    truth = verify_labels(labels)
    if values.ndim != 2 or values.shape != (len(truth), len(DR_CLASSES)):
        raise ValueError("Calibration probabilities must have shape (samples, 5).")
    if not np.isfinite(values).all() or np.any(values < 0):
        raise ValueError("Calibration probabilities must be finite and non-negative.")
    if not np.allclose(values.sum(axis=1), 1.0, atol=1e-3):
        raise ValueError("Each calibration probability row must sum to 1.")

    logits = np.log(np.clip(values, 1e-12, 1.0))
    best_temperature, best_loss = 1.0, float("inf")
    for temperature in np.exp(np.linspace(np.log(0.05), np.log(10.0), 200)):
        scaled_logits = logits / temperature
        scaled_logits -= scaled_logits.max(axis=1, keepdims=True)
        scaled = np.exp(scaled_logits)
        scaled /= scaled.sum(axis=1, keepdims=True)
        loss = -np.log(np.clip(scaled[np.arange(len(truth)), truth], 1e-12, 1)).mean()
        if loss < best_loss:
            best_temperature, best_loss = float(temperature), float(loss)
    return best_temperature


def get_class_probabilities(model: Any, image: Image.Image) -> np.ndarray:
    if not isinstance(image, Image.Image):
        raise ValueError("A decoded image is required for model inference.")
    tf = _tensorflow()
    pixels = tf.convert_to_tensor(np.asarray(image.convert("RGB"), dtype=np.uint8))
    batch = tf.image.resize_with_pad(pixels, IMAGE_SIZE[0], IMAGE_SIZE[1])
    batch = tf.expand_dims(tf.cast(batch, tf.float32), axis=0)
    raw = model.predict(batch, verbose=0)
    probabilities = np.asarray(raw, dtype=np.float64)
    if probabilities.shape != (1, len(DR_CLASSES)):
        raise ValueError("Model must return one probability for each of the five DR classes.")
    probabilities = probabilities[0]
    if (
        not np.isfinite(probabilities).all()
        or np.any(probabilities < 0)
        or not np.isclose(probabilities.sum(), 1.0, atol=1e-3)
    ):
        raise ValueError("Model output is not a valid five-class probability distribution.")
    return probabilities


def get_prediction_confidence(probabilities: Sequence[float] | np.ndarray) -> float:
    values = np.asarray(probabilities, dtype=np.float64)
    if values.shape != (len(DR_CLASSES),) or not np.isfinite(values).all():
        raise ValueError("Expected five finite class probabilities.")
    return float(np.max(values))


def check_prediction_reliability(
    probabilities: Sequence[float] | np.ndarray,
    minimum_confidence: float = 0.6,
    minimum_margin: float = 0.15,
) -> dict[str, Any]:
    values = np.asarray(probabilities, dtype=np.float64)
    if (
        values.shape != (len(DR_CLASSES),)
        or not np.isfinite(values).all()
        or np.any(values < 0)
        or not np.isclose(values.sum(), 1.0, atol=1e-3)
    ):
        raise ValueError("Expected a valid five-class probability distribution.")
    ordered = np.sort(values)
    confidence = float(ordered[-1])
    margin = float(ordered[-1] - ordered[-2])
    reliable = confidence >= minimum_confidence and margin >= minimum_margin
    return {
        "reliable": reliable,
        "confidence": confidence,
        "margin": margin,
        "method": "confidence-and-margin threshold; not clinically validated",
        "message": (
            "Model output is relatively decisive; this is not a guarantee of correctness."
            if reliable
            else "Model output is uncertain; do not rely on this prediction."
        ),
    }


def predict_dr(
    model: Any,
    image: Image.Image,
    temperature: float = 1.0,
) -> dict[str, Any]:
    probabilities = apply_temperature_calibration(
        get_class_probabilities(model, image), temperature
    )
    predicted_index = int(np.argmax(probabilities))
    reliability = check_prediction_reliability(probabilities)
    return {
        "predicted_index": predicted_index,
        "predicted_grade": DR_CLASSES[predicted_index],
        "probabilities": probabilities,
        "confidence": get_prediction_confidence(probabilities),
        "reliability": reliability,
    }


def generate_prediction_summary(prediction: dict[str, Any]) -> str:
    grade = prediction["predicted_grade"]
    confidence = float(prediction["confidence"]) * 100
    reliability = prediction["reliability"]
    warning = "" if reliability["reliable"] else " The output is uncertain."
    return (
        f"Model output: {grade} ({confidence:.1f}% softmax score)."
        f"{warning} This is experimental research output, not a medical diagnosis."
    )


def _labels_from_batch(labels: Any) -> np.ndarray:
    values = np.asarray(labels)
    return np.argmax(values, axis=1) if values.ndim > 1 else values.astype(np.int64)


def _classification_metrics(truth: np.ndarray, predicted: np.ndarray) -> dict[str, Any]:
    matrix = np.zeros((len(DR_CLASSES), len(DR_CLASSES)), dtype=np.int64)
    for actual, guess in zip(truth, predicted):
        matrix[int(actual), int(guess)] += 1
    class_metrics = {}
    precision_values, recall_values, f1_values, specificity_values = [], [], [], []
    for index, name in enumerate(DR_CLASSES):
        true_positive = int(matrix[index, index])
        false_positive = int(matrix[:, index].sum() - true_positive)
        false_negative = int(matrix[index, :].sum() - true_positive)
        true_negative = int(matrix.sum() - true_positive - false_positive - false_negative)
        precision = true_positive / (true_positive + false_positive) if true_positive + false_positive else 0.0
        recall = true_positive / (true_positive + false_negative) if true_positive + false_negative else 0.0
        specificity = true_negative / (true_negative + false_positive) if true_negative + false_positive else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        support = int(matrix[index, :].sum())
        class_metrics[name] = {
            "precision": precision,
            "recall": recall,
            "sensitivity": recall,
            "specificity": specificity,
            "f1": f1,
            "support": support,
        }
        precision_values.append(precision)
        recall_values.append(recall)
        f1_values.append(f1)
        specificity_values.append(specificity)
    total = int(matrix.sum())
    supports = np.asarray([matrix[index, :].sum() for index in range(len(DR_CLASSES))])
    weighted_f1 = float(np.average(f1_values, weights=supports)) if total else 0.0
    expected = float(
        sum(matrix[i, j] * (i - j) ** 2 for i in range(len(DR_CLASSES)) for j in range(len(DR_CLASSES)))
    )
    row_marginals = matrix.sum(axis=1)
    column_marginals = matrix.sum(axis=0)
    expected_disagreement = float(
        sum(
            row_marginals[i] * column_marginals[j] * (i - j) ** 2
            for i in range(len(DR_CLASSES))
            for j in range(len(DR_CLASSES))
        )
        / total
    ) if total else 0.0
    quadratic_weighted_kappa = (
        1.0 - expected / expected_disagreement
        if expected_disagreement > 0
        else None
    )
    return {
        "sample_count": total,
        "accuracy": float(np.trace(matrix) / total) if total else 0.0,
        "precision_macro": float(np.mean(precision_values)),
        "recall_macro": float(np.mean(recall_values)),
        "balanced_accuracy": float(np.mean(recall_values)),
        "sensitivity_macro": float(np.mean(recall_values)),
        "specificity_macro": float(np.mean(specificity_values)),
        "f1_macro": float(np.mean(f1_values)),
        "f1_weighted": weighted_f1,
        "quadratic_weighted_kappa": quadratic_weighted_kappa,
        "confusion_matrix": matrix.tolist(),
        "class_metrics": class_metrics,
    }


def _collect_dataset_predictions(model: Any, dataset: Any) -> tuple[np.ndarray, np.ndarray]:
    all_truth, all_probabilities = [], []
    for images, labels in dataset:
        probabilities = np.asarray(model.predict(images, verbose=0), dtype=np.float64)
        if (
            probabilities.ndim != 2
            or probabilities.shape[1] != len(DR_CLASSES)
            or not np.isfinite(probabilities).all()
            or np.any(probabilities < 0)
        ):
            raise ValueError("Model must return finite non-negative five-class probabilities.")
        all_probabilities.append(probabilities)
        all_truth.extend(_labels_from_batch(labels).tolist())
    if not all_truth:
        raise ValueError("Dataset contains no labels.")
    truth = verify_labels(all_truth)
    probabilities = np.concatenate(all_probabilities, axis=0)
    if len(truth) != len(probabilities):
        raise ValueError("Dataset labels and predictions have different lengths.")
    if not np.allclose(probabilities.sum(axis=1), 1.0, atol=1e-3):
        raise ValueError("Model outputs must sum to 1 for every sample.")
    return probabilities, truth


def evaluate_model(
    model: Any,
    dataset: Any,
    temperature: float = 1.0,
) -> dict[str, Any]:
    probabilities, truth = _collect_dataset_predictions(model, dataset)
    calibrated = np.asarray(
        [apply_temperature_calibration(row, temperature) for row in probabilities]
    )
    metrics = _classification_metrics(truth, calibrated.argmax(axis=1))
    metrics["test_loss"] = float(
        -np.log(
            np.clip(
                calibrated[np.arange(len(truth)), truth],
                1e-12,
                1.0,
            )
        ).mean()
    )
    metrics["evaluated_at"] = datetime.now(timezone.utc).isoformat()
    return metrics


def save_metrics(metrics: dict[str, Any], path: str | os.PathLike[str]) -> Path:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = destination.with_suffix(destination.suffix + ".tmp")
    temporary_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    os.replace(temporary_path, destination)
    return destination
