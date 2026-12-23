from __future__ import annotations

import json
import math
import os
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config import DR_CLASSES, PROJECT_DIR


HISTORY_DB_PATH = Path(
    os.environ.get(
        "RETINAAI_HISTORY_DB",
        str(PROJECT_DIR / "prediction_history.db"),
    )
).expanduser()
REPORTS_DIR = PROJECT_DIR / "reports"


def _connect() -> sqlite3.Connection:
    HISTORY_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(HISTORY_DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS screenings (
            screening_id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            created_at TEXT NOT NULL,
            image_name TEXT NOT NULL,
            predicted_grade TEXT NOT NULL,
            confidence REAL NOT NULL,
            probabilities_json TEXT,
            quality_status TEXT NOT NULL,
            model_version TEXT NOT NULL,
            report_path TEXT
        )
        """
    )
    existing_columns = {
        row["name"]
        for row in connection.execute("PRAGMA table_info(screenings)").fetchall()
    }
    if "probabilities_json" not in existing_columns:
        connection.execute("ALTER TABLE screenings ADD COLUMN probabilities_json TEXT")
    connection.execute(
        "CREATE INDEX IF NOT EXISTS screenings_user_created "
        "ON screenings(user_id, created_at DESC)"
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


def initialize_history_database() -> None:
    connection = _connect()
    connection.close()


def create_screening_record(
    user_id: str,
    image_name: str,
    predicted_grade: str,
    confidence: float,
    quality_status: str,
    model_version: str,
    report_path: str | None = None,
    screening_id: str | None = None,
    probabilities: list[float] | None = None,
) -> dict[str, Any]:
    if not user_id or not user_id.strip():
        raise ValueError("An authenticated user identifier is required.")
    if predicted_grade not in DR_CLASSES:
        raise ValueError("Predicted grade must match one of the configured DR classes.")
    if not 0 <= float(confidence) <= 1:
        raise ValueError("Confidence must be between 0 and 1.")
    if probabilities is not None:
        if (
            len(probabilities) != len(DR_CLASSES)
            or any(not math.isfinite(float(value)) or float(value) < 0 for value in probabilities)
            or not math.isclose(sum(float(value) for value in probabilities), 1.0, abs_tol=1e-3)
        ):
            raise ValueError("Probabilities must contain five finite values summing to 1.")
    if report_path:
        resolved_report = Path(report_path).resolve()
        if (
            resolved_report.parent != REPORTS_DIR.resolve()
            or resolved_report.suffix.lower() != ".pdf"
            or not resolved_report.is_file()
        ):
            raise ValueError("Report reference must point to a saved PDF in the reports directory.")

    record = {
        "screening_id": screening_id or uuid.uuid4().hex,
        "user_id": user_id.strip(),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "image_name": Path(image_name.replace("\\", "/")).name,
        "predicted_grade": predicted_grade,
        "confidence": float(confidence),
        "probabilities_json": (
            json.dumps([float(value) for value in probabilities])
            if probabilities is not None
            else None
        ),
        "quality_status": quality_status,
        "model_version": model_version or "unspecified",
        "report_path": report_path,
    }
    with _database() as connection:
        connection.execute(
            """
            INSERT INTO screenings (
                screening_id, user_id, created_at, image_name, predicted_grade,
                confidence, probabilities_json, quality_status, model_version, report_path
            ) VALUES (
                :screening_id, :user_id, :created_at, :image_name, :predicted_grade,
                :confidence, :probabilities_json, :quality_status, :model_version, :report_path
            )
            """,
            record,
        )
    return record


def get_screening_history(
    user_id: str,
    start_date: str | None = None,
    end_date: str | None = None,
    predicted_grade: str | None = None,
    search: str | None = None,
) -> list[dict[str, Any]]:
    if not user_id or not user_id.strip():
        raise ValueError("An authenticated user identifier is required.")
    clauses = ["user_id = ?"]
    values: list[Any] = [user_id.strip()]
    if start_date:
        clauses.append("date(created_at) >= date(?)")
        values.append(start_date)
    if end_date:
        clauses.append("date(created_at) <= date(?)")
        values.append(end_date)
    if predicted_grade:
        clauses.append("predicted_grade = ?")
        values.append(predicted_grade)
    if search:
        clauses.append("image_name LIKE ?")
        values.append(f"%{search.strip()}%")
    query = (
        "SELECT screening_id, user_id, created_at, image_name, predicted_grade, "
        "confidence, probabilities_json, quality_status, model_version, report_path "
        f"FROM screenings WHERE {' AND '.join(clauses)} "
        "ORDER BY created_at DESC"
    )
    with _database() as connection:
        rows = connection.execute(query, values).fetchall()
    return [dict(row) for row in rows]


def get_screening(user_id: str, screening_id: str) -> dict[str, Any] | None:
    if not user_id or not user_id.strip():
        raise ValueError("An authenticated user identifier is required.")
    with _database() as connection:
        row = connection.execute(
            "SELECT screening_id, user_id, created_at, image_name, predicted_grade, "
            "confidence, probabilities_json, quality_status, model_version, report_path "
            "FROM screenings WHERE user_id = ? AND screening_id = ?",
            (user_id.strip(), screening_id),
        ).fetchone()
    return dict(row) if row else None


def delete_screening(user_id: str, screening_id: str) -> bool:
    if not user_id or not user_id.strip():
        raise ValueError("An authenticated user identifier is required.")
    record = get_screening(user_id, screening_id)
    if record is None:
        return False
    with _database() as connection:
        cursor = connection.execute(
            "DELETE FROM screenings WHERE user_id = ? AND screening_id = ?",
            (user_id.strip(), screening_id),
        )
    if cursor.rowcount == 1 and record["report_path"]:
        report_path = Path(record["report_path"]).resolve()
        if report_path.parent == REPORTS_DIR.resolve() and report_path.suffix.lower() == ".pdf":
            report_path.unlink(missing_ok=True)
    return cursor.rowcount == 1


def save_report_file(screening_id: str, contents: bytes) -> str:
    if (
        not isinstance(screening_id, str)
        or not screening_id
        or any(
            character not in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
            for character in screening_id
        )
    ):
        raise ValueError("Screening ID contains unsupported characters.")
    if not contents.startswith(b"%PDF-"):
        raise ValueError("Report contents are not a PDF.")
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    destination = (REPORTS_DIR / f"{screening_id}.pdf").resolve()
    if destination.parent != REPORTS_DIR.resolve():
        raise ValueError("Report path is outside the configured reports directory.")
    temporary_path = destination.with_suffix(".pdf.tmp")
    temporary_path.write_bytes(contents)
    os.replace(temporary_path, destination)
    return str(destination)


def read_screening_report(user_id: str, screening_id: str) -> bytes:
    record = get_screening(user_id, screening_id)
    if record is None or not record["report_path"]:
        raise FileNotFoundError("No report is available for this screening.")
    report_path = Path(record["report_path"]).resolve()
    if report_path.parent != REPORTS_DIR.resolve() or report_path.suffix.lower() != ".pdf":
        raise ValueError("Stored report path is invalid.")
    return report_path.read_bytes()
