"""Module 1 - Data Ingestion & Storage: serialization and file persistence.

Owner: Ashvin. User stories US-M1-05 to US-M1-08.
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
from typing import Any

from ingestion.credit_applicant import CreditApplicant

DEFAULT_DATA_FILE = "data/applicants.txt"


def _safe_str(value: Any, fallback: str = "") -> str:
    if not isinstance(value, str):
        return fallback
    return " ".join(value.strip().split())


def _safe_int(value: Any, fallback: int = 0) -> int:
    if isinstance(value, bool):
        return fallback
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return fallback
    return parsed


def _safe_float(value: Any, fallback: float = 0.0) -> float:
    if isinstance(value, bool):
        return fallback
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return fallback
    if not math.isfinite(parsed):
        return fallback
    return round(parsed, 2)


def _serialize_accounts(raw_accounts: Any) -> list[dict[str, Any]]:
    if not isinstance(raw_accounts, list):
        return []
    serialized: list[dict[str, Any]] = []
    for acc in raw_accounts:
        if not isinstance(acc, dict):
            continue
        opened = acc.get("opened")
        closed = acc.get("closed")
        serialized.append(
            {
                "name": _safe_str(acc.get("name"), ""),
                "credit_limit": _safe_float(acc.get("credit_limit"), 0.0),
                "current_balance": _safe_float(acc.get("current_balance"), 0.0),
                "opened": opened.strip() if isinstance(opened, str) and opened.strip() else None,
                "closed": closed.strip() if isinstance(closed, str) and closed.strip() else None,
            }
        )
    return serialized


def serialize_applicant(applicant: CreditApplicant) -> str:
    """US-M1-05: Convert an applicant into one serialized text row.

    Uses type checking, field mapping, delimiter escaping and fallbacks
    for missing attributes.

    Args:
        applicant: The applicant to serialize.

    Returns:
        The applicant as a single serialized string (JSON row).
    """
    if not isinstance(applicant, CreditApplicant):
        raise TypeError("Expected a CreditApplicant instance.")

    applicant_id = _safe_str(getattr(applicant, "applicant_id", None), "").upper()
    if not applicant_id:
        raise ValueError("Applicant must have a non-empty applicant_id.")

    raw_accounts = getattr(applicant, "accounts", None)
    if raw_accounts is None:
        raw_accounts = getattr(applicant, "credit_accounts", [])

    payload = {
        "applicant_id": applicant_id,
        "name": _safe_str(getattr(applicant, "name", None), ""),
        "age": _safe_int(getattr(applicant, "age", None), 0),
        "monthly_income": _safe_float(getattr(applicant, "monthly_income", None), 0.0),
        "monthly_expenses": _safe_float(getattr(applicant, "monthly_expenses", None), 0.0),
        "total_debt": _safe_float(getattr(applicant, "total_debt", None), 0.0),
        "credit_limit": _safe_float(getattr(applicant, "credit_limit", None), 0.0),
        "current_balance": _safe_float(getattr(applicant, "current_balance", None), 0.0),
        "accounts": _serialize_accounts(raw_accounts),
    }

    return json.dumps(payload, separators=(",", ":"), ensure_ascii=False)


def save_applicant_record(
    serialized_record: str,
    file_path: str = DEFAULT_DATA_FILE,
) -> bool:
    """US-M1-06: Append a serialized applicant row to the data file.

    Verifies the directory path and write permission, flushes the
    stream and recovers from write errors.

    Args:
        serialized_record: A row produced by serialize_applicant().
        file_path: Path of the data file.

    Returns:
        True if the record was saved, otherwise False.
    """
    if not isinstance(serialized_record, str):
        return False

    cleaned_record = serialized_record.strip()
    if not cleaned_record or "\n" in cleaned_record or "\r" in cleaned_record:
        return False

    if not isinstance(file_path, (str, Path)) or not str(file_path).strip():
        return False

    target = Path(file_path)
    parent = target.parent

    try:
        parent.mkdir(parents=True, exist_ok=True)
        if not os.access(parent, os.W_OK):
            return False
        if target.exists() and (target.is_dir() or not os.access(target, os.W_OK)):
            return False

        with target.open("a", encoding="utf-8") as handle:
            handle.write(f"{cleaned_record}\n")
            handle.flush()
            os.fsync(handle.fileno())
        return True
    except OSError:
        return False


def load_applicant_records(file_path: str = DEFAULT_DATA_FILE) -> list:
    """US-M1-07: Read every raw row from the data file into memory.

    Handles a missing file, an empty file, permission errors and read
    errors.

    Args:
        file_path: Path of the data file.

    Returns:
        A list of raw text rows (empty if there is nothing to load).
    """
    if not isinstance(file_path, (str, Path)) or not str(file_path).strip():
        return []

    target = Path(file_path)

    try:
        if not target.exists() or target.is_dir():
            return []
        if not os.access(target, os.R_OK):
            return []

        with target.open("r", encoding="utf-8") as handle:
            rows = [line.rstrip("\r\n") for line in handle if line.strip()]
        return rows
    except OSError:
        return []


def parse_applicant_records(raw_rows: list) -> tuple:
    """US-M1-08: Parse raw rows back into CreditApplicant objects.

    Checks row integrity, casts types, recovers missing fields and logs
    rows that have to be skipped.

    Args:
        raw_rows: Rows returned by load_applicant_records().

    Returns:
        (list of CreditApplicant objects, list of skipped-row messages)
    """
    raise NotImplementedError
