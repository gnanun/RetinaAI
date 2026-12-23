import io
import unittest

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from utils.image_preprocessing import (
    denoise_image,
    enhance_illumination,
    enhance_retina,
    improve_contrast,
    normalize_image,
    preprocess_image,
    resize_image,
)
from utils.image_validation import (
    assess_image_quality,
    check_blur,
    detect_fundus_image,
    validate_file,
    validate_image_dimensions,
    validate_image_format,
)
from utils.fundus_detector import (
    ENSEMBLE_CONFIG_PATH,
    FUNDUS_MODEL_DIR,
    predict_fundus_probability,
)


def encoded_image(image, image_format="PNG"):
    output = io.BytesIO()
    image.save(output, format=image_format)
    return output.getvalue()


class ImageValidationTests(unittest.TestCase):
    def setUp(self):
        self.image = Image.new("RGB", (320, 240), (120, 90, 80))
        ImageDraw.Draw(self.image).rectangle((50, 40, 260, 200), fill=(200, 180, 160))
        self.png_bytes = encoded_image(self.image)

    def test_validate_supported_file_and_matching_format(self):
        self.assertEqual(validate_file(self.png_bytes, "retina.png"), self.png_bytes)
        self.assertEqual(validate_image_format(self.png_bytes, "retina.png"), "PNG")

    def test_reject_extension_format_mismatch_and_corrupt_data(self):
        with self.assertRaisesRegex(ValueError, "extension"):
            validate_file(self.png_bytes, "retina.jpg")
        with self.assertRaisesRegex(ValueError, "corrupted"):
            validate_file(b"not an image", "retina.png")
        with self.assertRaisesRegex(ValueError, "Only JPG"):
            validate_file(self.png_bytes, "retina.bmp")

    def test_blur_score_decreases_after_blurring_a_sharp_pattern(self):
        image = Image.new("L", (256, 256), 0)
        draw = ImageDraw.Draw(image)
        for coordinate in range(0, 256, 16):
            draw.rectangle((coordinate, 0, coordinate + 7, 255), fill=255)
        sharpness = check_blur(image)["score"]
        blurred_sharpness = check_blur(image.filter(ImageFilter.GaussianBlur(6)))["score"]
        self.assertGreater(sharpness, blurred_sharpness)

    def test_reject_small_images(self):
        with self.assertRaisesRegex(ValueError, "at least"):
            validate_image_dimensions(Image.new("RGB", (100, 100)))

    def test_fundus_detection_is_unavailable_without_a_classifier(self):
        result = detect_fundus_image(self.image)
        self.assertFalse(result["available"])
        self.assertIsNone(result["is_fundus"])

    def test_quality_report_does_not_claim_clinical_gradability(self):
        result = assess_image_quality(self.image)
        self.assertEqual(result["clinical_gradability"], "unavailable")

    def test_detector_probability_is_validated(self):
        with self.assertRaisesRegex(ValueError, "probability"):
            detect_fundus_image(self.image, lambda _: 1.5)

    def test_fundus_ensemble_configuration_is_complete(self):
        import json

        self.assertTrue(ENSEMBLE_CONFIG_PATH.is_file())
        config = json.loads(ENSEMBLE_CONFIG_PATH.read_text(encoding="utf-8"))
        self.assertEqual(config["method"], "Equal-weight Soft Voting")
        for model_name in config["models"]:
            self.assertTrue((FUNDUS_MODEL_DIR / model_name).is_file())

    def test_fundus_ensemble_returns_a_probability(self):
        probability = predict_fundus_probability(self.image)
        self.assertIsInstance(probability, float)
        self.assertGreaterEqual(probability, 0.0)
        self.assertLessEqual(probability, 1.0)


class ImagePreprocessingTests(unittest.TestCase):
    def setUp(self):
        self.image = Image.new("RGB", (400, 200), (50, 80, 120))

    def test_resize_preserves_aspect_ratio_with_padding(self):
        result = resize_image(self.image, (224, 224))
        self.assertEqual(result.size, (224, 224))
        self.assertEqual(result.getpixel((0, 0)), (0, 0, 0))

    def test_preprocess_returns_expected_shape_and_normalization(self):
        result = preprocess_image(self.image, size=(128, 128), normalize=True)
        self.assertEqual(result.shape, (128, 128, 3))
        self.assertEqual(result.dtype, np.float32)
        self.assertGreaterEqual(float(result.min()), 0)
        self.assertLessEqual(float(result.max()), 1)

    def test_normalize_rejects_out_of_range_pixels(self):
        with self.assertRaisesRegex(ValueError, "0–255"):
            normalize_image(np.array([[-1]], dtype=np.float32))

    def test_enhancement_helpers_preserve_rgb_images(self):
        for result in (
            denoise_image(self.image),
            improve_contrast(self.image),
            enhance_illumination(self.image),
            enhance_retina(self.image),
        ):
            self.assertEqual(result.mode, "RGB")
            self.assertEqual(result.size, self.image.size)


if __name__ == "__main__":
    unittest.main()
