from __future__ import annotations

import os
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config import PROJECT_DIR


REFERRAL_DB_PATH = Path(
    os.environ.get(
        "RETINAAI_PATIENT_DB",
        str(PROJECT_DIR / "retinaai_health.sqlite"),
    )
).expanduser()


@contextmanager
def _database():
    connection = sqlite3.connect(REFERRAL_DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute(
        """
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
            created_at TEXT NOT NULL
        )
        """
    )
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def create_referral(
    patient_id: str,
    screening_id: str,
    urgency: str,
    *,
    provider_name: str = "",
    provider_specialty: str = "",
    provider_clinic: str = "",
    provider_address: str = "",
    provider_contact: str = "",
    appointment_at: str = "",
    notes: str = "",
) -> dict[str, Any]:
    if urgency not in {"Routine", "Prompt", "Urgent"}:
        raise ValueError("Referral urgency must be Routine, Prompt, or Urgent.")
    now = datetime.now(timezone.utc).isoformat()
    record = {
        "referral_id": f"REF-{uuid.uuid4().hex[:10].upper()}",
        "screening_id": screening_id,
        "patient_id": patient_id,
        "provider_name": provider_name.strip() or None,
        "provider_specialty": provider_specialty.strip() or None,
        "provider_clinic": provider_clinic.strip() or None,
        "provider_address": provider_address.strip() or None,
        "provider_contact": provider_contact.strip() or None,
        "referral_urgency": urgency,
        "referral_status": "Pending",
        "appointment_at": appointment_at.strip() or None,
        "notes": notes.strip() or None,
        "created_at": now,
    }
    with _database() as connection:
        connection.execute(
            """
            INSERT INTO referrals (
                referral_id, screening_id, patient_id, provider_name,
                provider_specialty, provider_clinic, provider_address,
                provider_contact, referral_urgency, referral_status,
                appointment_at, notes, created_at
            ) VALUES (
                :referral_id, :screening_id, :patient_id, :provider_name,
                :provider_specialty, :provider_clinic, :provider_address,
                :provider_contact, :referral_urgency, :referral_status,
                :appointment_at, :notes, :created_at
            )
            """,
            record,
        )
    return record


def list_referrals(patient_id: str | None = None) -> list[dict[str, Any]]:
    sql = "SELECT * FROM referrals"
    values: tuple[Any, ...] = ()
    if patient_id:
        sql += " WHERE patient_id = ?"
        values = (patient_id,)
    sql += " ORDER BY created_at DESC"
    with _database() as connection:
        return [dict(row) for row in connection.execute(sql, values).fetchall()]
