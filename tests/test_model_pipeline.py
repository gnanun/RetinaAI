import csv
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from utils.model_pipeline import (
    apply_temperature_calibration,
    calculate_class_weights,
    calibrate_predictions,
    check_prediction_reliability,
    create_train_validation_split,
    evaluate_model,
    load_dataset,
    load_model,
    predict_dr,
    verify_labels,
)
from config import MODEL_PATH


class ModelPipelineTests(unittest.TestCase):
    def test_tensorflow_import_load_and_synthetic_inference(self):
        import tensorflow as tf

        self.assertGreaterEqual(int(tf.__version__.split(".")[0]), 2)
        model = load_model(MODEL_PATH)
        self.assertEqual(tuple(model.input_shape), (None, 224, 224, 3))
        self.assertEqual(tuple(model.output_shape), (None, 5))

        prediction = predict_dr(model, Image.new("RGB", (224, 224), (128, 128, 128)))
        probabilities = np.asarray(prediction["probabilities"], dtype=np.float64)
        self.assertEqual(probabilities.shape, (5,))
        self.assertTrue(np.isfinite(probabilities).all())
        self.assertTrue(np.all(probabilities >= 0))
        self.assertAlmostEqual(float(probabilities.sum()), 1.0, places=3)
        self.assertIn(prediction["predicted_grade"], [
            "No DR",
            "Mild DR",
            "Moderate DR",
            "Severe DR",
            "Proliferative DR",
        ])

    def test_verify_labels_accepts_supported_names_and_rejects_unknown_values(self):
        np.testing.assert_array_equal(
            verify_labels(["No DR", "Mild NPDR", "4"]),
            np.array([0, 1, 4]),
        )
        with self.assertRaisesRegex(ValueError, "Unknown"):
            verify_labels(["unlabelled"])
        with self.assertRaisesRegex(ValueError, "between"):
            verify_labels([5])

    def test_load_dataset_resolves_manifest_paths_and_checks_images(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            Image.new("RGB", (224, 224)).save(root / "image.png")
            with (root / "manifest.csv").open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(
                    stream,
                    fieldnames=["image_path", "label", "patient_id"],
                )
                writer.writeheader()
                writer.writerow(
                    {
                        "image_path": "image.png",
                        "label": "No DR",
                        "patient_id": "patient-1",
                    }
                )

            records = load_dataset(root / "manifest.csv")
            self.assertEqual(len(records), 1)
            self.assertEqual(records[0]["label"], 0)
            self.assertEqual(records[0]["group_id"], "patient-1")
            self.assertTrue(Path(records[0]["image_path"]).is_absolute())

    def test_load_dataset_requires_patient_or_group_identifiers(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            Image.new("RGB", (224, 224)).save(root / "image.png")
            with (root / "manifest.csv").open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=["image_path", "label"])
                writer.writeheader()
                writer.writerow({"image_path": "image.png", "label": "No DR"})

            with self.assertRaisesRegex(ValueError, "patient"):
                load_dataset(root / "manifest.csv")

    def test_split_is_deterministic_stratified_and_disjoint(self):
        records = [
            {
                "image_path": f"{label}_{index}.jpg",
                "label": label,
                "group_id": f"patient-{label}-{index}",
            }
            for label in range(5)
            for index in range(10)
        ]
        first = create_train_validation_split(records, random_state=17)
        second = create_train_validation_split(records, random_state=17)
        self.assertEqual(first, second)
        paths = {
            name: {record["image_path"] for record in split}
            for name, split in first.items()
        }
        self.assertFalse(paths["train"] & paths["validation"])
        self.assertFalse(paths["train"] & paths["test"])
        self.assertFalse(paths["validation"] & paths["test"])
        for split in first.values():
            self.assertEqual({record["label"] for record in split}, set(range(5)))

    def test_split_rejects_too_small_classes_to_prevent_empty_partitions(self):
        records = [
            {
                "image_path": f"{label}_{index}.jpg",
                "label": label,
                "group_id": f"patient-{label}-{index}",
            }
            for label in range(5)
            for index in range(2)
        ]
        with self.assertRaisesRegex(ValueError, "at least 3"):
            create_train_validation_split(records)

    def test_grouped_split_keeps_all_images_from_a_patient_together(self):
        records = [
            {
                "image_path": f"{label}_{patient}_{eye}.jpg",
                "label": label,
                "group_id": f"patient-{label}-{patient}",
            }
            for label in range(5)
            for patient in range(10)
            for eye in ("left", "right")
        ]
        splits = create_train_validation_split(records, random_state=23)
        assignments = {}
        for split_name, split in splits.items():
            for record in split:
                assignments.setdefault(record["group_id"], set()).add(split_name)
        self.assertEqual(len(assignments), 50)
        self.assertTrue(all(len(split_names) == 1 for split_names in assignments.values()))

    def test_split_requires_all_five_classes(self):
        records = [
            {
                "image_path": f"{label}_{index}.jpg",
                "label": label,
                "group_id": f"patient-{label}-{index}",
            }
            for label in range(4)
            for index in range(3)
        ]
        with self.assertRaisesRegex(ValueError, "missing required"):
            create_train_validation_split(records)

    def test_class_weights_balance_imbalanced_labels(self):
        weights = calculate_class_weights([0, 0, 0, 1])
        self.assertLess(weights[0], weights[1])
        self.assertAlmostEqual(0.6666667, weights[0], places=5)

    def test_calibration_and_reliability_validate_and_summarize_probabilities(self):
        probabilities = np.array([[0.7, 0.1, 0.1, 0.05, 0.05], [0.1, 0.6, 0.1, 0.1, 0.1]])
        temperature = calibrate_predictions(probabilities, [0, 1])
        self.assertGreater(temperature, 0)
        calibrated = apply_temperature_calibration(probabilities[0], temperature)
        self.assertAlmostEqual(float(calibrated.sum()), 1.0, places=6)
        self.assertTrue(check_prediction_reliability(probabilities[0])["reliable"])
        self.assertFalse(check_prediction_reliability([0.22] * 4 + [0.12])["reliable"])

    def test_evaluate_model_reports_metrics_from_predictions(self):
        class FakeModel:
            def predict(self, images, verbose=0):
                return np.asarray(images)

        dataset = [
            (
                np.array([[0.8, 0.1, 0.05, 0.03, 0.02], [0.1, 0.7, 0.1, 0.05, 0.05]]),
                np.array([0, 1]),
            )
        ]
        metrics = evaluate_model(FakeModel(), dataset)
        self.assertEqual(metrics["sample_count"], 2)
        self.assertEqual(metrics["accuracy"], 1.0)
        self.assertEqual(metrics["confusion_matrix"][0][0], 1)
        self.assertIn("quadratic_weighted_kappa", metrics)
        self.assertIn("class_metrics", metrics)
        self.assertAlmostEqual(metrics["balanced_accuracy"], metrics["recall_macro"])

    def test_split_rejects_records_without_patient_group_identifiers(self):
        records = [
            {"image_path": f"{label}_{index}.jpg", "label": label}
            for label in range(5)
            for index in range(3)
        ]
        with self.assertRaisesRegex(ValueError, "patient/group ID"):
            create_train_validation_split(records)


if __name__ == "__main__":
    unittest.main()
