import json
import tempfile
import unittest
from pathlib import Path

from utils.model_artifacts import (
    load_confusion_matrix,
    load_evaluation_metrics,
    load_model_metadata,
)


class ModelArtifactTests(unittest.TestCase):
    def test_metrics_and_metadata_are_loaded_without_inventing_missing_values(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            metrics_path = root / "metrics.json"
            metadata_path = root / "metadata.json"
            metrics_path.write_text(json.dumps({"accuracy": 0.8}), encoding="utf-8")
            metadata_path.write_text(json.dumps({"version": "v1"}), encoding="utf-8")

            self.assertEqual(load_evaluation_metrics(metrics_path), {"accuracy": 0.8})
            self.assertEqual(load_model_metadata(metadata_path), {"version": "v1"})
            self.assertIsNone(load_confusion_matrix(root / "missing.csv"))

    def test_confusion_matrix_must_be_five_by_five_and_nonnegative(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "matrix.csv"
            path.write_text(",".join(["0"] * 5) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "5 × 5"):
                load_confusion_matrix(path)

            path.write_text(
                "\n".join(",".join(["-1"] + ["0"] * 4) for _ in range(5)),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "negative"):
                load_confusion_matrix(path)


if __name__ == "__main__":
    unittest.main()
