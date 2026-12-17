import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from utils.feature_availability import FeatureUnavailableError, feature_status
from utils.gradcam import overlay_gradcam, visualize_gradcam
from utils.lesion_detection import detect_microaneurysms
from utils.retinal_structures import detect_optic_disc


class OptionalAnalysisTests(unittest.TestCase):
    def test_analysis_is_unavailable_without_validated_model_artifacts(self):
        image = Image.new("RGB", (32, 32), "white")
        with self.assertRaises(FeatureUnavailableError):
            detect_optic_disc(image)
        with self.assertRaises(FeatureUnavailableError):
            detect_microaneurysms(image)

    def test_feature_status_requires_validation_metadata(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            weights = root / "weights.keras"
            metadata = root / "metadata.json"
            weights.write_bytes(b"placeholder")
            metadata.write_text(
                json.dumps({"validated": True, "validated_features": ["vessels"]}),
                encoding="utf-8",
            )
            status = feature_status("lesion_detection", weights, metadata)
            self.assertFalse(status["available"])
            self.assertIn("not marked validated", status["message"])

    def test_gradcam_overlay_validates_shape_and_preserves_image_dimensions(self):
        image = Image.new("RGB", (20, 10), (100, 120, 140))
        heatmap = np.zeros((10, 20), dtype=np.float32)
        heatmap[5, 10] = 1
        overlay = overlay_gradcam(image, heatmap)
        self.assertEqual(visualize_gradcam(image, heatmap).size, image.size)
        self.assertEqual(overlay.size, image.size)
        with self.assertRaisesRegex(ValueError, "dimensions"):
            overlay_gradcam(image, np.zeros((5, 5), dtype=np.float32))


if __name__ == "__main__":
    unittest.main()
