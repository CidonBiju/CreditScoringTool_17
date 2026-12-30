"""Module 1 - Data Ingestion & Storage: interactive CLI menu.

Owner: Ashvin. User story US-M1-09.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional, Union

from ingestion.applicant_input import (
    create_applicant_profile,
    input_financial_data,
    validate_financial_data,
)
from ingestion.applicant_storage import (
    DEFAULT_DATA_FILE,
    load_applicant_records,
    parse_applicant_records,
    save_applicant_record,
    serialize_applicant,
)
from ingestion.credit_applicant import CreditApplicant


def _load_existing_applicants(file_path: Union[str, Path]) -> list[CreditApplicant]:
    rows = load_applicant_records(file_path)
    applicants, skipped = parse_applicant_records(rows)
    for message in skipped:
        print(f"Warning: {message}")
    return applicants


def _map_accounts_to_model(raw_accounts: list[dict]) -> list[dict]:
    mapped: list[dict] = []
    for idx, acc in enumerate(raw_accounts, start=1):
        if not isinstance(acc, dict):
            continue
        closed_val = acc.get("closed")
        raw_status = acc.get("status")
        status = (
            raw_status.strip().lower()
            if isinstance(raw_status, str) and raw_status.strip()
            else ("closed" if closed_val else "open")
        )
        raw_type = acc.get("type")
        acc_type = (
            raw_type.strip().lower()
            if isinstance(raw_type, str) and raw_type.strip()
            else str(acc.get("name", "")).strip()
        )
        raw_id = acc.get("id")
        acc_id = (
            raw_id.strip()
            if isinstance(raw_id, str) and raw_id.strip()
            else f"ACC-{idx}"
        )
        mapped.append(
            {
                "id": acc_id,
                "type": acc_type,
                "balance": acc.get("balance", acc.get("current_balance", 0.0)),
                "limit": acc.get("limit", acc.get("credit_limit", 0.0)),
                "status": status,
                "opened": acc.get("opened"),
                "closed": closed_val,
            }
        )
    return mapped


def _handle_add_applicant(file_path: Union[str, Path]) -> Optional[CreditApplicant]:
    existing_applicants = _load_existing_applicants(file_path)
    existing_ids = [
        app.applicant_id.strip().upper()
        for app in existing_applicants
        if isinstance(app.applicant_id, str) and app.applicant_id.strip()
    ]

    try:
        applicant = create_applicant_profile(existing_ids)
        financial_data = input_financial_data()
    except (ValueError, EOFError, KeyboardInterrupt) as exc:
        print(f"Applicant entry cancelled: {exc}")
        return None

    errors = validate_financial_data(financial_data)
    if errors:
        print("Financial validation failed: " + "; ".join(errors))
        return None

    applicant.monthly_income = float(financial_data.get("monthly_income", 0.0))
    income_type_val = financial_data.get("income_type", "salaried")
    applicant.income_type = (
        income_type_val.strip().lower()
        if isinstance(income_type_val, str) and income_type_val.strip()
        else "salaried"
    )
    applicant.housing_payment = float(financial_data.get("housing_payment", 0.0))
    applicant.loan_payments = float(financial_data.get("loan_payments", 0.0))
    applicant.card_balance = float(
        financial_data.get("card_balance", financial_data.get("current_balance", 0.0))
    )
    applicant.card_min_payment = float(financial_data.get("card_min_payment", 0.0))
    if isinstance(financial_data.get("accounts"), list):
        applicant.accounts = _map_accounts_to_model(financial_data["accounts"])

    try:
        serialized = serialize_applicant(applicant)
    except (TypeError, ValueError) as exc:
        print(f"Serialization failed: {exc}")
        return None

    if not save_applicant_record(serialized, file_path):
        print("Error: could not save applicant record.")
        return None

    print(f"Saved applicant {applicant.applicant_id}.")
    return applicant


def _handle_list_applicants(file_path: Union[str, Path]) -> list[CreditApplicant]:
    applicants = _load_existing_applicants(file_path)
    if not applicants:
        print("No saved applicants found.")
        return []

    for app in applicants:
        print(f"{app.applicant_id} | {app.name} | age={app.age}")
    return applicants


def _handle_find_applicant(file_path: Union[str, Path]) -> Optional[CreditApplicant]:
    query = input("Enter applicant ID: ").strip().upper()
    if not query:
        print("Applicant ID cannot be blank.")
        return None

    applicants = _load_existing_applicants(file_path)
    for app in applicants:
        if app.applicant_id.strip().upper() == query:
            print(
                f"Found {app.applicant_id}: {app.name} "
                f"(age={app.age}, income={app.monthly_income})"
            )
            return app

    print(f"Applicant '{query}' not found.")
    return None


def run_ingestion_menu(
    file_path: Union[str, Path] = DEFAULT_DATA_FILE,
    max_invalid_choices: int = 10,
) -> None:
    """US-M1-09: Run the interactive Module 1 CLI menu loop."""
    invalid_choices = 0

    while True:
        print("\n=== Module 1: Applicant Ingestion Menu ===")
        print("1. Add applicant")
        print("2. List applicants")
        print("3. Find applicant by ID")
        print("0. Exit")

        try:
            choice = input("Select an option: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting menu.")
            break

        if choice in ("0", "q", "quit", "exit"):
            print("Goodbye.")
            break
        if choice == "1":
            _handle_add_applicant(file_path)
            invalid_choices = 0
        elif choice == "2":
            _handle_list_applicants(file_path)
            invalid_choices = 0
        elif choice == "3":
            _handle_find_applicant(file_path)
            invalid_choices = 0
        else:
            invalid_choices += 1
            print(f"Invalid option '{choice}'.")
            if invalid_choices >= max_invalid_choices:
                print("Too many invalid choices; returning.")
                break


def run_main_menu(
    file_path: Union[str, Path] = DEFAULT_DATA_FILE,
    max_invalid_choices: int = 10,
) -> None:
    """Entry-point alias expected by main.py."""
    run_ingestion_menu(file_path=file_path, max_invalid_choices=max_invalid_choices)