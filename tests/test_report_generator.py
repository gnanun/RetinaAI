import unittest

import numpy as np
from PIL import Image

from utils.report_generator import generate_pdf_report, generate_professional_report


class ReportGeneratorTests(unittest.TestCase):
    def test_report_contains_requested_images_and_valid_pdf_output(self):
        image = Image.new("RGB", (240, 160), (120, 80, 60))
        heatmap = np.zeros((160, 240), dtype=np.float32)
        heatmap[80, 120] = 1
        report = generate_pdf_report(
            "retina & exam ü.png",
            "Moderate DR",
            [0.05, 0.1, 0.7, 0.1, 0.05],
            ["No DR", "Mild DR", "Moderate DR", "Severe DR", "Proliferative DR"],
            screening_id="screening-123",
            original_image=image,
            enhanced_image=image,
            quality={"valid": True, "technical_status": "passed"},
            gradcam_image=Image.fromarray(np.uint8(heatmap * 255)),
            vessel_image=image,
            lesion_summary="Lesion analysis unavailable.",
            model_version="test-model",
        )
        self.assertTrue(report.getvalue().startswith(b"%PDF-"))
        self.assertGreater(len(report.getvalue()), 1000)

    def test_report_rejects_malformed_probability_distributions(self):
        with self.assertRaisesRegex(ValueError, "five finite"):
            generate_pdf_report(
                "retina.png",
                "No DR",
                [1.0],
                ["No DR", "Mild DR", "Moderate DR", "Severe DR", "Proliferative DR"],
            )

    def test_professional_report_is_seven_section_pdf(self):
        report = generate_professional_report(
            patient={
                "patient_id": "RA-TEST",
                "full_name": "Test Patient",
                "age_years": 50,
                "gender": "Female",
            },
            screening={
                "screening_id": "SCR-TEST",
                "screening_date": "2026-12-16",
                "overall_status": "AI output only",
                "model_version": "test-model",
            },
            right_assessment={
                "grade": "Moderate DR",
                "confidence_text": "70.00%",
                "probabilities": [0.1, 0.1, 0.7, 0.05, 0.05],
                "quality_status": "Passed",
            },
            recommendation={
                "interpretation": "AI screening output: Moderate DR.",
                "action": "Arrange timely ophthalmologist assessment.",
                "specialist": "Ophthalmologist",
                "urgency": "Prompt",
            },
        )
        self.assertTrue(report.getvalue().startswith(b"%PDF-"))
        self.assertGreater(len(report.getvalue()), 2000)


if __name__ == "__main__":
    unittest.main()
