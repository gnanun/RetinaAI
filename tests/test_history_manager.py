import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from utils.history_manager import (
    create_screening_record,
    delete_screening,
    get_screening,
    get_screening_history,
    read_screening_report,
    save_report_file,
)


class HistoryManagerTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        root = Path(self.temporary_directory.name)
        self.db_path = root / "history.sqlite"
        self.reports_path = root / "reports"
        self.db_patch = patch("utils.history_manager.HISTORY_DB_PATH", self.db_path)
        self.reports_patch = patch("utils.history_manager.REPORTS_DIR", self.reports_path)
        self.db_patch.start()
        self.reports_patch.start()
        self.addCleanup(self.temporary_directory.cleanup)
        self.addCleanup(self.db_patch.stop)
        self.addCleanup(self.reports_patch.stop)

    def test_records_are_isolated_by_user_and_searchable(self):
        create_screening_record("alice", "retina-one.png", "No DR", 0.8, "passed", "v1")
        create_screening_record("bob", "retina-two.png", "Mild DR", 0.7, "passed", "v1")

        alice_records = get_screening_history("alice", search="one")
        self.assertEqual(len(alice_records), 1)
        self.assertEqual(alice_records[0]["image_name"], "retina-one.png")
        self.assertEqual(get_screening_history("alice", search="two"), [])
        self.assertIsNone(get_screening("alice", alice_records[0]["screening_id"] + "missing"))

    def test_report_download_and_delete_are_user_scoped(self):
        screening_id = "a" * 32
        report_bytes = b"%PDF-1.4\nreport"
        report_path = save_report_file(screening_id, report_bytes)
        create_screening_record(
            "alice",
            "retina.png",
            "Moderate DR",
            0.75,
            "passed",
            "v1",
            report_path=report_path,
            screening_id=screening_id,
            probabilities=[0.1, 0.2, 0.4, 0.2, 0.1],
        )

        with self.assertRaises(FileNotFoundError):
            read_screening_report("bob", screening_id)
        self.assertEqual(read_screening_report("alice", screening_id), report_bytes)
        self.assertEqual(
            get_screening("alice", screening_id)["probabilities_json"],
            "[0.1, 0.2, 0.4, 0.2, 0.1]",
        )
        self.assertFalse(delete_screening("bob", screening_id))
        self.assertTrue(delete_screening("alice", screening_id))
        self.assertFalse(Path(report_path).exists())
        self.assertIsNone(get_screening("alice", screening_id))

    def test_patient_screening_id_reports_are_saved(self):
        screening_id = "SCR-A1B2C3D4E5F6"
        report_path = save_report_file(screening_id, b"%PDF-1.4\npatient report")

        self.assertTrue(Path(report_path).is_file())
        self.assertEqual(Path(report_path).name, f"{screening_id}.pdf")

    def test_invalid_screening_values_and_non_pdf_reports_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "user identifier"):
            create_screening_record("", "image.png", "No DR", 0.8, "passed", "v1")
        with self.assertRaisesRegex(ValueError, "Confidence"):
            create_screening_record("alice", "image.png", "No DR", 1.5, "passed", "v1")
        with self.assertRaisesRegex(ValueError, "not a PDF"):
            save_report_file("a" * 32, b"not a pdf")
        with self.assertRaisesRegex(ValueError, "five finite"):
            create_screening_record(
                "alice",
                "image.png",
                "No DR",
                0.8,
                "passed",
                "v1",
                probabilities=[1.0, 0.0],
            )


if __name__ == "__main__":
    unittest.main()
