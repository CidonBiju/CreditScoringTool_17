"""Module 1 - Data Ingestion & Storage: serialization and file persistence.

Owner: Ashvin. User stories US-M1-05 to US-M1-08.
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
from typing import Any, Union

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
    except (TypeError, ValueError, OverflowError):
        return fallback
    return parsed


def _safe_float(value: Any, fallback: float = 0.0) -> float:
    if isinstance(value, bool):
        return fallback
    try:
        parsed = float(value)
    except (TypeError, ValueError, OverflowError):
        return fallback
    if not math.isfinite(parsed):
        return fallback
    return round(parsed, 2)


def _optional_amount(value: Any) -> Optional[float]:
    """Missing or unreadable amounts require correction, not a zero-cost assumption."""
    if isinstance(value, bool):
        return None
    try:
        amount = float(value)
    except (ValueError, TypeError, OverflowError):
        return None
    return round(amount, 2) if math.isfinite(amount) and amount >= 0 else None


def _serialize_accounts(raw_accounts: Any) -> list[dict[str, Any]]:
    if not isinstance(raw_accounts, list):
        return []
    serialized: list[dict[str, Any]] = []
    for acc in raw_accounts:
        if not isinstance(acc, dict):
            continue
        opened = acc.get("opened")
        closed = acc.get("closed")
        raw_balance = acc.get("balance", acc.get("current_balance", 0.0))
        raw_limit = acc.get("limit", acc.get("credit_limit", 0.0))
        serialized.append(
            {
                "id": _safe_str(acc.get("id"), ""),
                "name": _safe_str(acc.get("name"), ""),
                "type": _safe_str(acc.get("type", acc.get("name")), ""),
                "balance": _safe_float(raw_balance, 0.0),
                "limit": _safe_float(raw_limit, 0.0),
                "status": _safe_str(acc.get("status"), ""),
                "opened": (
                    opened.strip()
                    if isinstance(opened, str) and opened.strip()
                    else None
                ),
                "closed": (
                    closed.strip()
                    if isinstance(closed, str) and closed.strip()
                    else None
                ),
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
        "monthly_income": _safe_float(
            getattr(applicant, "monthly_income", None), 0.0
        ),
        "income_type": (
            _safe_str(getattr(applicant, "income_type", None), "salaried")
            or "salaried"
        ),
        "monthly_expenses": _optional_amount(applicant.monthly_expenses),
        "credit_limit": _optional_amount(applicant.credit_limit),
        "total_debt": _optional_amount(applicant.total_debt),
        "housing_payment": _safe_float(
            getattr(applicant, "housing_payment", None), 0.0
        ),
        "loan_payments": _safe_float(
            getattr(applicant, "loan_payments", None), 0.0
        ),
        "card_balance": _safe_float(
            getattr(applicant, "card_balance", None), 0.0
        ),
        "card_min_payment": _safe_float(
            getattr(applicant, "card_min_payment", None), 0.0
        ),
        "accounts": _serialize_accounts(raw_accounts),
        "payment_records": list(getattr(applicant, "payment_records", []) or []),
        "public_records": list(getattr(applicant, "public_records", []) or []),
        "searches": list(getattr(applicant, "searches", []) or []),
        "score_history": list(getattr(applicant, "score_history", []) or []),
    }

    return json.dumps(payload, separators=(",", ":"), ensure_ascii=False)


def save_applicant_record(
    serialized_record: str,
    file_path: Union[str, Path] = DEFAULT_DATA_FILE,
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
        if target.exists() and (
            target.is_dir() or not os.access(target, os.W_OK)
        ):
            return False

        # A manually imported file may end without a newline.
        separator = ""
        if target.exists() and target.stat().st_size:
            with target.open("rb") as existing:
                existing.seek(-1, os.SEEK_END)
                if existing.read(1) not in (b"\n", b"\r"):
                    separator = "\n"
        with target.open("a", encoding="utf-8") as handle:
            handle.write(f"{separator}{cleaned_record}\n")
            handle.flush()
            os.fsync(handle.fileno())
        return True
    except OSError:
        return False


def load_applicant_records(
    file_path: Union[str, Path] = DEFAULT_DATA_FILE,
) -> list:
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
    """US-M1-08: Return the latest readable revision per normalised applicant ID.

    Checks row integrity, casts types, recovers missing fields and logs
    rows that have to be skipped.

    Args:
        raw_rows: Rows returned by load_applicant_records().

    Returns:
        (list of CreditApplicant objects, list of skipped-row messages)
    """
    # Each append is a revision. Keep first-seen display order and latest values.
    applicants: dict[str, CreditApplicant] = {}
    skipped: list[str] = []

    if not isinstance(raw_rows, list):
        return [], ["raw_rows must be a list."]

    for idx, row in enumerate(raw_rows, start=1):
        if not isinstance(row, str):
            skipped.append(f"Row {idx}: skipped non-string row.")
            continue

        cleaned = row.strip()
        if not cleaned:
            skipped.append(f"Row {idx}: skipped blank row.")
            continue

        try:
            payload = json.loads(cleaned)
        except json.JSONDecodeError as exc:
            skipped.append(f"Row {idx}: invalid JSON ({exc.msg}).")
            continue

        if not isinstance(payload, dict):
            skipped.append(f"Row {idx}: JSON payload must be an object.")
            continue

        applicant_id = _safe_str(payload.get("applicant_id"), "").upper()
        if not applicant_id:
            skipped.append(f"Row {idx}: missing or blank applicant_id.")
            continue

        name = _safe_str(payload.get("name"), "")
        age = _safe_int(payload.get("age"), 0)

        applicant = CreditApplicant(
            applicant_id=applicant_id,
            name=name,
            age=age,
            monthly_income=_safe_float(payload.get("monthly_income"), 0.0),
            income_type=(
                _safe_str(payload.get("income_type"), "salaried") or "salaried"
            ),
            monthly_expenses=_optional_amount(payload.get("monthly_expenses")),
            credit_limit=_optional_amount(payload.get("credit_limit")),
            total_debt=_optional_amount(payload.get("total_debt")),
            housing_payment=_safe_float(payload.get("housing_payment"), 0.0),
            loan_payments=_safe_float(payload.get("loan_payments"), 0.0),
            card_balance=_safe_float(payload.get("card_balance"), 0.0),
            card_min_payment=_safe_float(payload.get("card_min_payment"), 0.0),
            accounts=_serialize_accounts(payload.get("accounts")),
            payment_records=(
                payload.get("payment_records")
                if isinstance(payload.get("payment_records"), list)
                else []
            ),
            public_records=(
                payload.get("public_records")
                if isinstance(payload.get("public_records"), list)
                else []
            ),
            searches=(
                payload.get("searches")
                if isinstance(payload.get("searches"), list)
                else []
            ),
            score_history=(
                payload.get("score_history")
                if isinstance(payload.get("score_history"), list)
                else []
            ),
        )
        previous = applicants.get(applicant_id)
        if previous is not None and not applicant.score_history:
            # An update from an older client can omit the monthly snapshots.
            applicant.score_history = previous.score_history
        applicants[applicant_id] = applicant

    return list(applicants.values()), skipped
