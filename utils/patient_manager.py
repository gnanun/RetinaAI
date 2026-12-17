from __future__ import annotations

import hashlib
import io
import json
import os
import re
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from config import PROJECT_DIR
from utils import history_manager


PATIENT_DB_PATH = Path(
    os.environ.get(
        "RETINAAI_PATIENT_DB",
        str(PROJECT_DIR / "retinaai_health.sqlite"),
    )
).expanduser()


def _connect() -> sqlite3.Connection:
    PATIENT_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(PATIENT_DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS patients (
            patient_id TEXT PRIMARY KEY,
            full_name TEXT NOT NULL,
            date_of_birth TEXT,
            age_years INTEGER,
            gender TEXT,
            contact_number TEXT,
            email TEXT,
            address TEXT,
            diabetes_type TEXT,
            diabetes_duration TEXT,
            medical_history TEXT,
            eye_history TEXT,
            consent_image_processing INTEGER NOT NULL DEFAULT 0,
            consent_data_storage INTEGER NOT NULL DEFAULT 0,
            consent_updated_at TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS patients_name_dob
        ON patients(full_name, date_of_birth);

        CREATE TABLE IF NOT EXISTS screening_sessions (
            screening_id TEXT PRIMARY KEY,
            patient_id TEXT NOT NULL,
            created_by TEXT NOT NULL,
            screening_date TEXT NOT NULL,
            screening_centre TEXT,
            referring_provider TEXT,
            diabetes_history TEXT,
            eye_examined TEXT,
            examination_notes TEXT,
            screening_operator TEXT,
            right_grade TEXT,
            left_grade TEXT,
            right_confidence REAL,
            left_confidence REAL,
            right_probabilities_json TEXT,
            left_probabilities_json TEXT,
            quality_status TEXT,
            overall_status TEXT,
            model_version TEXT,
            report_path TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY(patient_id) REFERENCES patients(patient_id)
        );
        CREATE INDEX IF NOT EXISTS screening_patient_date
        ON screening_sessions(patient_id, screening_date DESC);

        CREATE TABLE IF NOT EXISTS referrals (
            referral_id TEXT PRIMARY KEY,
            screening_id TEXT NOT NULL,
            patient_id TEXT NOT NULL,
            provider_name TEXT,
            provider_specialty TEXT,
            provider_clinic TEXT,
            provider_address TEXT,
            provider_contact TEXT,
            referral_urgency TEXT NOT NULL,
            referral_status TEXT NOT NULL DEFAULT 'Pending',
            appointment_at TEXT,
            notes TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY(screening_id) REFERENCES screening_sessions(screening_id),
            FOREIGN KEY(patient_id) REFERENCES patients(patient_id)
        );

        CREATE TABLE IF NOT EXISTS followups (
            followup_id TEXT PRIMARY KEY,
            patient_id TEXT NOT NULL,
            screening_id TEXT,
            followup_date TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending',
            reminder_consent INTEGER NOT NULL DEFAULT 0,
            notes TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY(patient_id) REFERENCES patients(patient_id)
        );

        CREATE TABLE IF NOT EXISTS clinician_reviews (
            review_id TEXT PRIMARY KEY,
            screening_id TEXT NOT NULL,
            patient_id TEXT NOT NULL,
            confirmed_findings TEXT,
            diagnosis TEXT,
            treatment_plan TEXT,
            medication TEXT,
            dosage_duration TEXT,
            followup_date TEXT,
            reviewer_name TEXT NOT NULL,
            reviewer_credentials TEXT NOT NULL,
            review_date TEXT NOT NULL,
            signature TEXT,
            approved INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            FOREIGN KEY(screening_id) REFERENCES screening_sessions(screening_id),
            FOREIGN KEY(patient_id) REFERENCES patients(patient_id)
        );

        CREATE TABLE IF NOT EXISTS patient_users (
            patient_id TEXT NOT NULL,
            username TEXT NOT NULL,
            linked_at TEXT NOT NULL,
            PRIMARY KEY(patient_id, username),
            FOREIGN KEY(patient_id) REFERENCES patients(patient_id)
        );
        """
    )
    return connection


@contextmanager
def _database():
    connection = _connect()
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def _clean(value: Any) -> str:
    return str(value).strip() if value is not None else ""


def _normal_name(value: str) -> str:
    return " ".join(value.strip().lower().split())


def register_patient(
    full_name: str,
    *,
    date_of_birth: str | date | None = None,
    age_years: int | None = None,
    gender: str = "",
    contact_number: str = "",
    email: str = "",
    address: str = "",
    diabetes_type: str = "",
    diabetes_duration: str = "",
    medical_history: str = "",
    eye_history: str = "",
    consent_image_processing: bool = False,
    consent_data_storage: bool = False,
    allow_duplicate: bool = False,
) -> dict[str, Any]:
    name = _clean(full_name)
    if len(name) < 2:
        raise ValueError("Full name is required.")
    dob = date_of_birth.isoformat() if isinstance(date_of_birth, date) else _clean(date_of_birth)
    if dob:
        try:
            date.fromisoformat(dob)
        except ValueError as error:
            raise ValueError("Date of birth must use YYYY-MM-DD.") from error
    if age_years is not None and (not isinstance(age_years, int) or age_years < 0 or age_years > 130):
        raise ValueError("Age must be between 0 and 130.")
    if not consent_image_processing or not consent_data_storage:
        raise ValueError("Both image-processing and data-storage consent are required.")

    now = datetime.now(timezone.utc).isoformat()
    with _database() as connection:
        if not allow_duplicate:
            candidates = connection.execute(
                "SELECT patient_id, full_name, date_of_birth, contact_number, email "
                "FROM patients"
            ).fetchall()
            for candidate in candidates:
                name_match = _normal_name(candidate["full_name"]) == _normal_name(name)
                dob_match = bool(dob and candidate["date_of_birth"] and dob == candidate["date_of_birth"])
                phone_match = bool(
                    contact_number.strip()
                    and candidate["contact_number"]
                    and contact_number.strip() == candidate["contact_number"]
                )
                if name_match and (dob_match or phone_match):
                    raise ValueError(
                        f"A possible duplicate patient exists: {candidate['patient_id']}."
                    )

        patient_id = f"RA-{uuid.uuid4().hex[:10].upper()}"
        record = {
            "patient_id": patient_id,
            "full_name": name,
            "date_of_birth": dob or None,
            "age_years": age_years,
            "gender": _clean(gender) or None,
            "contact_number": _clean(contact_number) or None,
            "email": _clean(email) or None,
            "address": _clean(address) or None,
            "diabetes_type": _clean(diabetes_type) or None,
            "diabetes_duration": _clean(diabetes_duration) or None,
            "medical_history": _clean(medical_history) or None,
            "eye_history": _clean(eye_history) or None,
            "consent_image_processing": int(consent_image_processing),
            "consent_data_storage": int(consent_data_storage),
            "consent_updated_at": now,
            "created_at": now,
            "updated_at": now,
        }
        connection.execute(
            """
            INSERT INTO patients (
                patient_id, full_name, date_of_birth, age_years, gender,
                contact_number, email, address, diabetes_type, diabetes_duration,
                medical_history, eye_history, consent_image_processing,
                consent_data_storage, consent_updated_at, created_at, updated_at
            ) VALUES (
                :patient_id, :full_name, :date_of_birth, :age_years, :gender,
                :contact_number, :email, :address, :diabetes_type, :diabetes_duration,
                :medical_history, :eye_history, :consent_image_processing,
                :consent_data_storage, :consent_updated_at, :created_at, :updated_at
            )
            """,
            record,
        )
    return record


def search_patients(query: str = "") -> list[dict[str, Any]]:
    clauses = []
    values: list[Any] = []
    if query.strip():
        term = f"%{query.strip()}%"
        clauses.append(
            "(patient_id LIKE ? OR full_name LIKE ? OR contact_number LIKE ? OR email LIKE ?)"
        )
        values.extend([term, term, term, term])
    sql = "SELECT * FROM patients"
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    sql += " ORDER BY updated_at DESC"
    with _database() as connection:
        return [dict(row) for row in connection.execute(sql, values).fetchall()]


def search_authorized_patients(
    query: str,
    username: str,
    role: str,
) -> list[dict[str, Any]]:
    role = role.strip().lower()
    if role in {"administrator", "reviewing_clinician"}:
        return search_patients(query)
    if role == "screening_operator":
        return search_patients(query)
    if role != "patient":
        return []
    username = username.strip()
    if not username:
        return []
    with _database() as connection:
        sql = (
            "SELECT p.* FROM patients p "
            "JOIN patient_users pu ON pu.patient_id = p.patient_id "
            "WHERE pu.username = ?"
        )
        values: list[Any] = [username]
        if query.strip():
            term = f"%{query.strip()}%"
            sql += (
                " AND (p.patient_id LIKE ? OR p.full_name LIKE ? "
                "OR p.contact_number LIKE ? OR p.email LIKE ?)"
            )
            values.extend([term, term, term, term])
        sql += " ORDER BY p.updated_at DESC"
        return [dict(row) for row in connection.execute(sql, values).fetchall()]


def get_authorized_patient(
    patient_id: str,
    username: str,
    role: str,
) -> dict[str, Any] | None:
    if not authorize_patient_access(patient_id, username, role):
        return None
    return get_patient(patient_id)


def get_patient(patient_id: str) -> dict[str, Any] | None:
    with _database() as connection:
        row = connection.execute(
            "SELECT * FROM patients WHERE patient_id = ?", (patient_id,)
        ).fetchone()
    return dict(row) if row else None


def link_patient_user(patient_id: str, username: str) -> None:
    if not get_patient(patient_id):
        raise KeyError("Patient not found.")
    username = username.strip()
    if not username:
        raise ValueError("Username is required.")
    now = datetime.now(timezone.utc).isoformat()
    with _database() as connection:
        connection.execute(
            """
            INSERT OR IGNORE INTO patient_users (
                patient_id, username, linked_at
            ) VALUES (?, ?, ?)
            """,
            (patient_id, username, now),
        )


def authorize_patient_access(
    patient_id: str,
    username: str,
    role: str,
) -> bool:
    role = role.strip().lower()
    if role in {"administrator", "screening_operator", "reviewing_clinician"}:
        return True
    if role != "patient":
        return False
    with _database() as connection:
        row = connection.execute(
            "SELECT 1 FROM patient_users WHERE patient_id = ? AND username = ?",
            (patient_id, username),
        ).fetchone()
    return row is not None


def update_patient(patient_id: str, updates: dict[str, Any]) -> dict[str, Any]:
    allowed = {
        "full_name", "date_of_birth", "age_years", "gender", "contact_number",
        "email", "address", "diabetes_type", "diabetes_duration",
        "medical_history", "eye_history", "consent_image_processing",
        "consent_data_storage",
    }
    unknown = set(updates) - allowed
    if unknown:
        raise ValueError(f"Unsupported patient fields: {', '.join(sorted(unknown))}")
    if not get_patient(patient_id):
        raise KeyError("Patient not found.")
    assignments = []
    values: list[Any] = []
    for field, value in updates.items():
        assignments.append(f"{field} = ?")
        values.append(int(value) if field.startswith("consent_") else value)
    assignments.append("updated_at = ?")
    values.append(datetime.now(timezone.utc).isoformat())
    values.append(patient_id)
    with _database() as connection:
        connection.execute(
            f"UPDATE patients SET {', '.join(assignments)} WHERE patient_id = ?",
            values,
        )
    return get_patient(patient_id) or {}


def create_screening_session(
    patient_id: str,
    created_by: str,
    *,
    screening_date: str | date,
    screening_centre: str = "",
    referring_provider: str = "",
    diabetes_history: str = "",
    eye_examined: str = "Both",
    examination_notes: str = "",
    screening_operator: str = "",
) -> dict[str, Any]:
    if not get_patient(patient_id):
        raise KeyError("Patient not found.")
    date_value = screening_date.isoformat() if isinstance(screening_date, date) else _clean(screening_date)
    try:
        date.fromisoformat(date_value)
    except ValueError as error:
        raise ValueError("Screening date must use YYYY-MM-DD.") from error
    if eye_examined not in {"Right", "Left", "Both"}:
        raise ValueError("Eye examined must be Right, Left, or Both.")
    now = datetime.now(timezone.utc).isoformat()
    record = {
        "screening_id": f"SCR-{uuid.uuid4().hex[:12].upper()}",
        "patient_id": patient_id,
        "created_by": created_by.strip(),
        "screening_date": date_value,
        "screening_centre": _clean(screening_centre) or None,
        "referring_provider": _clean(referring_provider) or None,
        "diabetes_history": _clean(diabetes_history) or None,
        "eye_examined": eye_examined,
        "examination_notes": _clean(examination_notes) or None,
        "screening_operator": _clean(screening_operator) or None,
        "overall_status": "In progress",
        "created_at": now,
    }
    with _database() as connection:
        connection.execute(
            """
            INSERT INTO screening_sessions (
                screening_id, patient_id, created_by, screening_date,
                screening_centre, referring_provider, diabetes_history,
                eye_examined, examination_notes, screening_operator,
                overall_status, created_at
            ) VALUES (
                :screening_id, :patient_id, :created_by, :screening_date,
                :screening_centre, :referring_provider, :diabetes_history,
                :eye_examined, :examination_notes, :screening_operator,
                :overall_status, :created_at
            )
            """,
            record,
        )
    return record


def get_patient_history(patient_id: str) -> dict[str, Any]:
    patient = get_patient(patient_id)
    if patient is None:
        raise KeyError("Patient not found.")
    with _database() as connection:
        screenings = [
            dict(row)
            for row in connection.execute(
                "SELECT * FROM screening_sessions WHERE patient_id = ? "
                "ORDER BY screening_date DESC, created_at DESC",
                (patient_id,),
            ).fetchall()
        ]
        referrals = [
            dict(row)
            for row in connection.execute(
                "SELECT * FROM referrals WHERE patient_id = ? "
                "ORDER BY created_at DESC",
                (patient_id,),
            ).fetchall()
        ]
        followups = [
            dict(row)
            for row in connection.execute(
                "SELECT * FROM followups WHERE patient_id = ? "
                "ORDER BY followup_date DESC",
                (patient_id,),
            ).fetchall()
        ]
        clinician_reviews = [
            dict(row)
            for row in connection.execute(
                "SELECT * FROM clinician_reviews WHERE patient_id = ? "
                "ORDER BY review_date DESC, created_at DESC",
                (patient_id,),
            ).fetchall()
        ]
    return {
        "patient": patient,
        "screenings": screenings,
        "referrals": referrals,
        "followups": followups,
        "clinician_reviews": clinician_reviews,
    }


def _safe_report_path(value: str | None) -> Path | None:
    if not value:
        return None
    path = Path(value).resolve()
    if (
        path.parent != history_manager.REPORTS_DIR.resolve()
        or path.suffix.lower() != ".pdf"
    ):
        return None
    return path


def build_patient_export(patient_id: str) -> tuple[bytes, list[str], str]:
    history = get_patient_history(patient_id)
    screening_history = []
    report_paths: dict[str, Path] = {}
    missing_reports: list[str] = []

    for screening in history["screenings"]:
        screening_id = screening["screening_id"]
        record = history_manager.get_screening("local", screening_id)
        if record:
            screening_history.append(
                {key: value for key, value in record.items() if key != "report_path"}
            )
        report_path = _safe_report_path(
            (record or {}).get("report_path") or screening.get("report_path")
        )
        if report_path is not None:
            report_paths[screening_id] = report_path
        elif (record or {}).get("report_path") or screening.get("report_path"):
            missing_reports.append(screening_id)

    report_files: list[tuple[str, bytes]] = []
    for screening_id, report_path in report_paths.items():
        if not report_path.is_file():
            missing_reports.append(screening_id)
            continue
        safe_id = re.sub(r"[^A-Za-z0-9_-]", "_", screening_id) or "screening"
        report_files.append((f"reports/{safe_id}.pdf", report_path.read_bytes()))

    export_data = {
        "patient": history["patient"],
        "screenings": [
            {key: value for key, value in record.items() if key != "report_path"}
            for record in history["screenings"]
        ],
        "screening_history": screening_history,
        "referrals": history["referrals"],
        "followups": history["followups"],
        "clinician_reviews": history["clinician_reviews"],
        "included_reports": [name for name, _ in report_files],
        "missing_reports": missing_reports,
    }
    output = io.BytesIO()
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        history_file = ZipInfo("patient_history.json", date_time=(1980, 1, 1, 0, 0, 0))
        history_file.compress_type = ZIP_DEFLATED
        archive.writestr(
            history_file,
            json.dumps(export_data, ensure_ascii=False, indent=2),
        )
        for name, contents in report_files:
            report_file = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            report_file.compress_type = ZIP_DEFLATED
            archive.writestr(report_file, contents)
    export_bytes = output.getvalue()
    fingerprint = hashlib.sha256(export_bytes).hexdigest()
    return export_bytes, missing_reports, fingerprint


def delete_patient(patient_id: str) -> bool:
    history = get_patient_history(patient_id)
    screening_ids = list(
        dict.fromkeys(screening["screening_id"] for screening in history["screenings"])
    )
    report_paths = {
        path
        for path in (
            _safe_report_path(screening.get("report_path"))
            for screening in history["screenings"]
        )
        if path is not None
    }
    report_paths_to_remove: set[Path] = set()

    if screening_ids:
        history_manager.initialize_history_database()

    with _database() as connection:
        history_schema = "main"
        if (
            screening_ids
            and PATIENT_DB_PATH.resolve() != history_manager.HISTORY_DB_PATH.resolve()
        ):
            connection.execute(
                "ATTACH DATABASE ? AS screening_history",
                (str(history_manager.HISTORY_DB_PATH.resolve()),),
            )
            history_schema = "screening_history"

        if screening_ids:
            placeholders = ",".join("?" for _ in screening_ids)
            screening_rows = connection.execute(
                f"SELECT report_path FROM {history_schema}.screenings "
                f"WHERE user_id = ? AND screening_id IN ({placeholders})",
                ["local", *screening_ids],
            ).fetchall()
            report_paths.update(
                path
                for path in (
                    _safe_report_path(row["report_path"])
                    for row in screening_rows
                )
                if path is not None
            )
            connection.execute(
                f"DELETE FROM {history_schema}.screenings "
                f"WHERE user_id = ? AND screening_id IN ({placeholders})",
                ["local", *screening_ids],
            )

        connection.execute("DELETE FROM clinician_reviews WHERE patient_id = ?", (patient_id,))
        connection.execute("DELETE FROM referrals WHERE patient_id = ?", (patient_id,))
        connection.execute("DELETE FROM followups WHERE patient_id = ?", (patient_id,))
        connection.execute("DELETE FROM patient_users WHERE patient_id = ?", (patient_id,))
        connection.execute("DELETE FROM screening_sessions WHERE patient_id = ?", (patient_id,))
        connection.execute("DELETE FROM patients WHERE patient_id = ?", (patient_id,))

        for report_path in tuple(report_paths):
            history_reference = connection.execute(
                f"SELECT 1 FROM {history_schema}.screenings "
                "WHERE report_path = ? LIMIT 1",
                (str(report_path),),
            ).fetchone()
            patient_reference = connection.execute(
                "SELECT 1 FROM screening_sessions WHERE report_path = ? LIMIT 1",
                (str(report_path),),
            ).fetchone()
            if history_reference is None and patient_reference is None:
                report_paths_to_remove.add(report_path)

    for report_path in report_paths_to_remove:
        try:
            report_path.unlink(missing_ok=True)
        except OSError as error:
            raise RuntimeError(
                "Patient and history records were deleted, but a report file could not be removed."
            ) from error
    return True


def schedule_followup(
    patient_id: str,
    screening_id: str | None,
    followup_date: str | date,
    *,
    reminder_consent: bool,
    notes: str = "",
) -> dict[str, Any]:
    if not get_patient(patient_id):
        raise KeyError("Patient not found.")
    date_value = followup_date.isoformat() if isinstance(followup_date, date) else _clean(followup_date)
    try:
        date.fromisoformat(date_value)
    except ValueError as error:
        raise ValueError("Follow-up date must use YYYY-MM-DD.") from error
    now = datetime.now(timezone.utc).isoformat()
    record = {
        "followup_id": f"FU-{uuid.uuid4().hex[:10].upper()}",
        "patient_id": patient_id,
        "screening_id": screening_id,
        "followup_date": date_value,
        "status": "Pending",
        "reminder_consent": int(reminder_consent),
        "notes": _clean(notes) or None,
        "created_at": now,
    }
    with _database() as connection:
        connection.execute(
            """
            INSERT INTO followups (
                followup_id, patient_id, screening_id, followup_date,
                status, reminder_consent, notes, created_at
            ) VALUES (
                :followup_id, :patient_id, :screening_id, :followup_date,
                :status, :reminder_consent, :notes, :created_at
            )
            """,
            record,
        )
    return record


def save_clinician_review(
    patient_id: str,
    screening_id: str,
    reviewer_name: str,
    reviewer_credentials: str,
    *,
    confirmed_findings: str = "",
    diagnosis: str = "",
    treatment_plan: str = "",
    medication: str = "",
    dosage_duration: str = "",
    followup_date: str = "",
    signature: str = "",
    approved: bool = False,
) -> dict[str, Any]:
    reviewer_name = _clean(reviewer_name)
    reviewer_credentials = _clean(reviewer_credentials)
    if not reviewer_name or not reviewer_credentials:
        raise ValueError("Reviewer name and credentials are required.")
    if approved and not signature:
        raise ValueError("An approved report requires a recorded signature or approval.")
    now = datetime.now(timezone.utc).isoformat()
    record = {
        "review_id": f"REV-{uuid.uuid4().hex[:10].upper()}",
        "screening_id": screening_id,
        "patient_id": patient_id,
        "confirmed_findings": _clean(confirmed_findings) or None,
        "diagnosis": _clean(diagnosis) or None,
        "treatment_plan": _clean(treatment_plan) or None,
        "medication": _clean(medication) or None,
        "dosage_duration": _clean(dosage_duration) or None,
        "followup_date": _clean(followup_date) or None,
        "reviewer_name": reviewer_name,
        "reviewer_credentials": reviewer_credentials,
        "review_date": now,
        "signature": _clean(signature) or None,
        "approved": int(approved),
        "created_at": now,
    }
    with _database() as connection:
        connection.execute(
            """
            INSERT INTO clinician_reviews (
                review_id, screening_id, patient_id, confirmed_findings,
                diagnosis, treatment_plan, medication, dosage_duration,
                followup_date, reviewer_name, reviewer_credentials,
                review_date, signature, approved, created_at
            ) VALUES (
                :review_id, :screening_id, :patient_id, :confirmed_findings,
                :diagnosis, :treatment_plan, :medication, :dosage_duration,
                :followup_date, :reviewer_name, :reviewer_credentials,
                :review_date, :signature, :approved, :created_at
            )
            """,
            record,
        )
    return record
