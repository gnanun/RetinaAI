from io import BytesIO
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from utils.history_manager import create_screening_record, get_screening
from utils.patient_manager import (
    authorize_patient_access,
    build_patient_export,
    create_screening_session,
    delete_patient,
    get_patient,
    get_patient_history,
    link_patient_user,
    register_patient,
    save_clinician_review,
    schedule_followup,
    search_patients,
)
from utils.referral_manager import create_referral
from utils.recommendation_engine import recommend_next_steps


class PatientManagementTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temporary_directory.name) / "patients.sqlite"
        self.history_db_path = Path(self.temporary_directory.name) / "history.sqlite"
        self.reports_path = Path(self.temporary_directory.name) / "reports"
        self.patch_db = patch("utils.patient_manager.PATIENT_DB_PATH", self.db_path)
        self.patch_history_db = patch(
            "utils.history_manager.HISTORY_DB_PATH", self.history_db_path
        )
        self.patch_reports = patch("utils.history_manager.REPORTS_DIR", self.reports_path)
        self.patch_referral_db = patch(
            "utils.referral_manager.REFERRAL_DB_PATH", self.db_path
        )
        self.patch_db.start()
        self.patch_history_db.start()
        self.patch_reports.start()
        self.patch_referral_db.start()
        self.addCleanup(self.temporary_directory.cleanup)
        self.addCleanup(self.patch_db.stop)
        self.addCleanup(self.patch_history_db.stop)
        self.addCleanup(self.patch_reports.stop)
        self.addCleanup(self.patch_referral_db.stop)

    def test_register_search_and_associate_screening(self):
        patient = register_patient(
            "Patient One",
            date_of_birth="1985-04-10",
            gender="Female",
            consent_image_processing=True,
            consent_data_storage=True,
        )
        screening = create_screening_session(
            patient["patient_id"],
            "operator-one",
            screening_date="2026-12-16",
            eye_examined="Both",
        )
        self.assertEqual(get_patient(patient["patient_id"])["full_name"], "Patient One")
        self.assertEqual(len(search_patients("Patient")), 1)
        history = get_patient_history(patient["patient_id"])
        self.assertEqual(history["screenings"][0]["screening_id"], screening["screening_id"])

    def test_duplicate_registration_is_blocked(self):
        register_patient(
            "Same Person",
            date_of_birth="1990-01-01",
            consent_image_processing=True,
            consent_data_storage=True,
        )
        with self.assertRaisesRegex(ValueError, "duplicate patient"):
            register_patient(
                "same person",
                date_of_birth="1990-01-01",
                consent_image_processing=True,
                consent_data_storage=True,
            )

    def test_inadequate_or_missing_eye_quality_overrides_grade(self):
        inadequate = recommend_next_steps(
            "Severe DR",
            image_quality_status="needs_review",
        )
        missing = recommend_next_steps(
            "No DR",
            missing_eye=True,
        )
        self.assertIn("Repeat", inadequate["action"])
        self.assertIn("missing", missing["interpretation"].lower())

    def test_signed_clinician_review_is_required_for_approval(self):
        patient = register_patient(
            "Clinical Patient",
            consent_image_processing=True,
            consent_data_storage=True,
        )
        screening = create_screening_session(
            patient["patient_id"],
            "clinician-one",
            screening_date="2026-12-16",
            eye_examined="Both",
        )
        with self.assertRaisesRegex(ValueError, "signature"):
            save_clinician_review(
                patient["patient_id"],
                screening["screening_id"],
                "Dr Test",
                "MBBS, Ophthalmology",
                approved=True,
            )

    def test_patient_cannot_access_an_unlinked_patient_record(self):
        first = register_patient(
            "First Patient",
            consent_image_processing=True,
            consent_data_storage=True,
        )
        second = register_patient(
            "Second Patient",
            consent_image_processing=True,
            consent_data_storage=True,
        )
        link_patient_user(first["patient_id"], "patient-one")

        self.assertTrue(
            authorize_patient_access(
                first["patient_id"],
                "patient-one",
                "patient",
            )
        )
        self.assertFalse(
            authorize_patient_access(
                second["patient_id"],
                "patient-one",
                "patient",
            )
        )

    def test_patient_export_includes_history_and_delete_removes_only_matching_records(self):
        patient = register_patient(
            "Export Patient",
            consent_image_processing=True,
            consent_data_storage=True,
        )
        screening = create_screening_session(
            patient["patient_id"],
            "operator-one",
            screening_date="2026-12-16",
            eye_examined="Right",
        )
        other_patient = register_patient(
            "Keep Patient",
            consent_image_processing=True,
            consent_data_storage=True,
        )
        other_screening = create_screening_session(
            other_patient["patient_id"],
            "operator-one",
            screening_date="2026-12-16",
            eye_examined="Left",
        )

        self.reports_path.mkdir(parents=True, exist_ok=True)
        report_file = self.reports_path / f"{screening['screening_id']}.pdf"
        report_file.write_bytes(b"%PDF-1.4\nreport")
        report_path = str(report_file)
        create_screening_record(
            "local",
            "retina.png",
            "Mild DR",
            0.8,
            "passed",
            "v1",
            report_path=report_path,
            screening_id=screening["screening_id"],
        )
        create_screening_record(
            "local",
            "other-retina.png",
            "No DR",
            0.9,
            "passed",
            "v1",
            screening_id=other_screening["screening_id"],
        )
        create_referral(
            patient["patient_id"],
            screening["screening_id"],
            "Routine",
            provider_name="Clinic",
        )
        schedule_followup(
            patient["patient_id"],
            screening["screening_id"],
            "2027-01-16",
            reminder_consent=True,
        )
        link_patient_user(patient["patient_id"], "export-patient")
        save_clinician_review(
            patient["patient_id"],
            screening["screening_id"],
            "Dr Example",
            "Ophthalmology",
        )

        export_data, missing_reports, fingerprint = build_patient_export(
            patient["patient_id"]
        )
        _, _, repeated_fingerprint = build_patient_export(patient["patient_id"])
        self.assertEqual(missing_reports, [])
        self.assertEqual(fingerprint, repeated_fingerprint)
        with ZipFile(BytesIO(export_data)) as archive:
            self.assertIn("patient_history.json", archive.namelist())
            self.assertIn(
                f"reports/{screening['screening_id']}.pdf",
                archive.namelist(),
            )
            exported_history = json.loads(archive.read("patient_history.json"))
        self.assertEqual(len(exported_history["referrals"]), 1)
        self.assertEqual(len(exported_history["followups"]), 1)
        self.assertEqual(len(exported_history["clinician_reviews"]), 1)
        self.assertEqual(exported_history["screening_history"][0]["predicted_grade"], "Mild DR")

        self.assertTrue(delete_patient(patient["patient_id"]))
        self.assertIsNone(get_patient(patient["patient_id"]))
        with self.assertRaisesRegex(KeyError, "Patient not found"):
            get_patient_history(patient["patient_id"])
        self.assertIsNone(get_screening("local", screening["screening_id"]))
        self.assertFalse(Path(report_path).exists())
        self.assertIsNotNone(get_patient(other_patient["patient_id"]))
        self.assertIsNotNone(get_screening("local", other_screening["screening_id"]))


if __name__ == "__main__":
    unittest.main()
