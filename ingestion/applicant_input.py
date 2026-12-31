"""Module 1 - Data Ingestion & Storage: text-based input and validation.

Owner: Ashvin. User stories US-M1-01 to US-M1-04.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation
import math
import re
from typing import Optional
from ingestion.credit_applicant import CreditApplicant, check_account_details

ALLOWED_INCOME_TYPES = ("salaried", "contract", "self_employed")
ALLOWED_ACCOUNT_TYPES = (
    "credit_card",
    "store_card",
    "overdraft",
    "loan",
    "mortgage",
    "current",
)
ALLOWED_ACCOUNT_STATUSES = ("open", "closed")
ALLOWED_PAYMENT_STATUSES = (
    "ON_TIME",
    "NO_PAYMENT_DUE",
    "LATE_30",
    "LATE_60",
    "LATE_90",
    "MISSED",
    "DEFAULT",
)


def create_applicant_profile(existing_ids: list) -> CreditApplicant:
    """US-M1-01: Capture a new applicant's name, ID and age via text prompts.

    Handles format checking, duplicate ID prevention and retry/fallback
    when the user enters invalid values.

    Args:
        existing_ids: IDs already used, to prevent duplicates.

    Returns:
        A new CreditApplicant with name, ID and age filled in.
    """
    # Normalise existing IDs upfront so "app-1001" and "APP-1001" are treated as the same ID
    taken_ids = {
        item.strip().upper()
        for item in (existing_ids or [])
        if isinstance(item, str) and item.strip()
    }

    max_attempts = 5

    for attempt in range(1, max_attempts + 1):
        # Collect raw text from the terminal prompts
        raw_name = input("Enter applicant full name: ")
        raw_id = input("Enter applicant ID (e.g. APP-1001): ")
        raw_age = input("Enter applicant age in years: ")

        # Tidy up spacing and casing before running validation rules
        cleaned_name = " ".join(raw_name.strip().split()) if isinstance(raw_name, str) else ""
        cleaned_id = raw_id.strip().upper() if isinstance(raw_id, str) else ""

        # Parse age carefully so non-numbers or decimals don't crash the program
        age_text = raw_age.strip() if isinstance(raw_age, str) else ""
        if not age_text or not re.fullmatch(r"[+-]?\d+", age_text):
            print("Age must be a whole number.")
            if attempt < max_attempts:
                print(f"Please try again (attempt {attempt} of {max_attempts}).")
            continue

        parsed_age = int(age_text)

        # Reuse validate_personal_info so format and boundary rules stay in one place
        errors = validate_personal_info(cleaned_name, cleaned_id, parsed_age)
        if cleaned_id and cleaned_id in taken_ids:
            errors.append(f"Applicant ID '{cleaned_id}' is already in use.")

        if not errors:
            # All checks passed—create the profile using CreditApplicant's default financial fields
            return CreditApplicant(
                applicant_id=cleaned_id,
                name=cleaned_name,
                age=parsed_age,
            )

        # Show what went wrong and let the user retry if attempts remain
        for err in errors:
            print(f"Error: {err}")

        if attempt < max_attempts:
            print(f"Please try again (attempt {attempt} of {max_attempts}).")

    # Fallback if the user keeps entering invalid values past the retry limit
    raise ValueError(
        f"Could not create applicant profile after {max_attempts} invalid attempts."
    )


def validate_personal_info(name: str, applicant_id: str, age: int) -> list:
    """US-M1-02: Validate personal information with multiple rules.

    Checks age boundaries, string length limits, illegal characters and
    the applicant ID pattern.

    Args:
        name: Applicant's full name.
        applicant_id: Applicant ID to check.
        age: Age in whole years.

    Returns:
        A list of error messages; an empty list means the data is valid.
    """
    errors: list[str] = []

    # 1. Validating the type, length and the characters of the name.
    if not isinstance(name, str):
        errors.append("Name must be text.")
    else:
        cleaned_name = " ".join(name.strip().split())
        if len(cleaned_name) < 2:
            errors.append("Name must be at least 2 characters long.")
        elif len(cleaned_name) > 100:
            errors.append("Name must not exceed 100 characters.")

        if cleaned_name and not re.fullmatch(r"[A-Za-zÀ-ÖØ-öø-ÿ' -]+", cleaned_name):
            errors.append("Name contains invalid characters.")

    # 2. Validating the type, length and format of the applicant ID.
    if not isinstance(applicant_id, str):
        errors.append("Applicant ID must be text.")
    else:
        cleaned_id = applicant_id.strip().upper()
        if not cleaned_id:
            errors.append("Applicant ID is required.")
        elif len(cleaned_id) < 4 or len(cleaned_id) > 15:
            errors.append("Applicant ID must be between 4 and 15 characters.")
        elif not re.fullmatch(r"[A-Z]{2,5}-\d{2,8}", cleaned_id):
            errors.append("Applicant ID must match format like APP-1234.")

    # 3. Validating the age, rejecting booleans.
    if isinstance(age, bool) or not isinstance(age, int):
        errors.append("Age must be a whole number.")
    elif age < 18:
        errors.append("Applicant must be at least 18 years old.")
    elif age > 120:
        errors.append("Age must not exceed 120.")

    return errors


def _prompt_amount(prompt_text: str, allow_zero: bool = True, max_attempts: int = 5) -> float:
    """Read a finite non-negative number from input(), re-prompting on invalid text."""
    for attempt in range(1, max_attempts + 1):
        raw_value = input(prompt_text)
        cleaned = raw_value.strip() if isinstance(raw_value, str) else ""

        try:
            amount = float(cleaned)
        except ValueError:
            print("Please enter a valid numeric amount.")
            if attempt < max_attempts:
                print(f"Try again (attempt {attempt} of {max_attempts}).")
            continue

        if not math.isfinite(amount) or amount < 0 or (not allow_zero and amount == 0):
            print("Amount must be a finite non-negative number.")
            if attempt < max_attempts:
                print(f"Try again (attempt {attempt} of {max_attempts}).")
            continue

        return round(amount, 2)

    raise ValueError(f"Exceeded {max_attempts} invalid attempts for prompt: {prompt_text}")


def _prompt_iso_date(
    prompt_text: str,
    allow_none: bool = False,
    min_date: Optional[str] = None,
    max_attempts: int = 5,
) -> Optional[str]:
    """Read a strict YYYY-MM-DD date string from input(), or None if allowed."""
    earliest = date.fromisoformat(min_date) if min_date else None

    for attempt in range(1, max_attempts + 1):
        raw_value = input(prompt_text)
        cleaned = raw_value.strip() if isinstance(raw_value, str) else ""

        if allow_none and (not cleaned or cleaned.lower() == "none"):
            return None

        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", cleaned):
            print("Date must be in YYYY-MM-DD format (e.g. 2020-11-01).")
            if attempt < max_attempts:
                print(f"Try again (attempt {attempt} of {max_attempts}).")
            continue

        try:
            parsed = date.fromisoformat(cleaned)
        except ValueError:
            print("Please enter a real calendar date (YYYY-MM-DD).")
            if attempt < max_attempts:
                print(f"Try again (attempt {attempt} of {max_attempts}).")
            continue

        if earliest is not None and parsed < earliest:
            print(f"Date cannot be earlier than {min_date}.")
            if attempt < max_attempts:
                print(f"Try again (attempt {attempt} of {max_attempts}).")
            continue

        return cleaned

    raise ValueError(f"Exceeded {max_attempts} invalid attempts for prompt: {prompt_text}")


def _prompt_choice(
    prompt_text: str,
    allowed_values: tuple[str, ...],
    default: str,
    max_attempts: int = 5,
) -> str:
    """Read one of allowed_values from input(), using default on blank input."""
    allowed_set = {item.lower() for item in allowed_values}
    default_cleaned = default.strip().lower()

    for attempt in range(1, max_attempts + 1):
        raw_value = input(prompt_text)
        cleaned = raw_value.strip().lower() if isinstance(raw_value, str) else ""

        if not cleaned:
            return default_cleaned

        if cleaned in allowed_set:
            return cleaned

        allowed_display = ", ".join(allowed_values)
        print(f"Please enter one of: {allowed_display} (or press Enter for '{default_cleaned}').")
        if attempt < max_attempts:
            print(f"Try again (attempt {attempt} of {max_attempts}).")

    raise ValueError(f"Exceeded {max_attempts} invalid attempts for prompt: {prompt_text}")


def _prompt_payment_records(max_records: int = 24) -> list[str]:
    """Collect payment statuses newest month first until 'done' or blank."""
    records: list[str] = []
    allowed_set = set(ALLOWED_PAYMENT_STATUSES)
    print(
        "Enter payment statuses newest month first "
        f"({', '.join(ALLOWED_PAYMENT_STATUSES)}); press Enter or type 'done' to finish."
    )
    while len(records) < max_records:
        raw = input(f"Payment #{len(records) + 1} status (or 'done'): ")
        cleaned = raw.strip().upper() if isinstance(raw, str) else ""
        if not cleaned or cleaned == "DONE":
            break
        if cleaned in allowed_set:
            records.append(cleaned)
        else:
            print(f"Invalid status '{cleaned}'. Allowed: {', '.join(ALLOWED_PAYMENT_STATUSES)}.")
    return records


def input_financial_data() -> dict:
    """US-M1-03: Collect debts, incomes, credit limits, accounts and payment history.

    Converts typed text to numbers in real time and re-prompts on
    conversion errors until the user finishes.

    Returns:
        A dict of the entered financial data.
    """
    monthly_income = _prompt_amount("Enter monthly income (£): ")
    income_type = _prompt_choice(
        "Enter income type (salaried/contract/self_employed, default salaried): ",
        ALLOWED_INCOME_TYPES,
        default="salaried",
    )
    housing_payment = _prompt_amount("Enter monthly housing payment (£): ")
    loan_payments = _prompt_amount("Enter monthly loan payments (£): ")
    monthly_expenses = _prompt_amount("Enter monthly living expenses excluding housing, loans and card payments (£): ")
    total_debt = _prompt_amount("Enter total existing debt (£): ")
    credit_limit = _prompt_amount("Enter total limit of open credit cards, store cards and overdrafts (£): ")
    current_balance = _prompt_amount("Enter total balance of open credit cards (£): ")
    card_min_payment = _prompt_amount("Enter minimum credit card payment (£): ")

    accounts: list[dict] = []
    while True:
        label_raw = input("Enter account name to add (or 'done' to finish): ")
        label = " ".join(label_raw.strip().split()) if isinstance(label_raw, str) else ""

        if not label:
            print("Account name cannot be blank. Type 'done' to finish.")
            continue

        if label.lower() == "done":
            break

        acc_index = len(accounts) + 1
        acc_type = _prompt_choice(
            f"Enter account type for {label} (credit_card/store_card/overdraft/loan/mortgage/current, default credit_card): ",
            ALLOWED_ACCOUNT_TYPES,
            default="credit_card",
        )
        acc_limit = _prompt_amount(f"Enter credit limit for {label} (£): ")
        acc_balance = _prompt_amount(f"Enter current balance for {label} (£): ")
        opened_date = _prompt_iso_date(f"Enter opened date for {label} (YYYY-MM-DD): ")
        closed_date = _prompt_iso_date(
            f"Enter closed date for {label} (YYYY-MM-DD or 'none' if open): ",
            allow_none=True,
            min_date=opened_date,
        )
        default_status = "closed" if closed_date else "open"
        acc_status = _prompt_choice(
            f"Enter account status for {label} (open/closed, default {default_status}): ",
            ALLOWED_ACCOUNT_STATUSES,
            default=default_status,
        )

        accounts.append(
            {
                "id": f"ACC-{acc_index}",
                "name": label,
                "type": acc_type,
                "balance": acc_balance,
                "limit": acc_limit,
                "credit_limit": acc_limit,
                "current_balance": acc_balance,
                "status": acc_status,
                "opened": opened_date,
                "closed": closed_date,
            }
        )

    payment_records = _prompt_payment_records()

    return {
        "monthly_income": monthly_income,
        "income_type": income_type,
        "housing_payment": housing_payment,
        "loan_payments": loan_payments,
        "monthly_expenses": monthly_expenses,
        "total_debt": total_debt,
        "credit_limit": credit_limit,
        "current_balance": current_balance,
        "card_balance": current_balance,
        "card_min_payment": card_min_payment,
        "accounts": accounts,
        "payment_records": payment_records,
        "public_records": [],
        "searches": [],
    }


def _parse_iso_date_strict(value: object) -> date | None:
    """Return a date object if value is a strict YYYY-MM-DD string, else None."""
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value.strip()):
        return None
    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        return None


def _validate_non_negative_number(
    value: object, max_val: float, label: str, errors: list[str]
) -> None:
    if isinstance(value, bool):
        errors.append(f"'{label}' must be a number.")
        return
    try:
        num = float(value)
    except (TypeError, ValueError):
        errors.append(f"'{label}' must be a valid number.")
        return
    if not math.isfinite(num) or num < 0 or num > max_val:
        errors.append(f"'{label}' must be between 0 and {max_val:.2f}.")


def check_card_total(total: float, accounts: list[dict]) -> None:
    """Use the open credit cards counted by the payoff simulation, in pennies."""
    combined = Decimal(0)
    try:
        reported = Decimal(str(total))
        if not reported.is_finite() or reported < 0:
            raise ValueError("Invalid total card balance.")
        if reported and not accounts:
            raise ValueError("Missing card details. Add matching open cards before assessment.")
        for account in accounts:
            kind = str(account.get("type", "")).strip().lower()
            default = "closed" if account.get("closed") else "open"
            status = str(account.get("status") or default).strip().lower()
            if kind != "credit_card" or status != "open":
                continue
            balance = Decimal(str(account.get("balance", account.get("current_balance"))))
            if not balance.is_finite() or balance < 0:
                raise ValueError("Invalid open credit card balance.")
            combined += balance
        if round(reported, 2) != round(combined, 2):
            raise ValueError("The total card balance must match the open credit cards.")
    except InvalidOperation as exc:
        raise ValueError("Invalid total card balance.") from exc


def validate_financial_data(financial_data: dict) -> list:
    """US-M1-04: Validate all financial inputs.

    Rejects negative values, missing fields, unrealistic amounts and
    values that cannot be parsed as numbers.

    Args:
        financial_data: The dict returned by input_financial_data().

    Returns:
        A list of error messages; an empty list means the data is valid.
    """
    errors: list[str] = []

    if not isinstance(financial_data, dict):
        return ["Financial data must be a dictionary."]

    # Realistic upper bounds to catch typos or absurd inputs
    amount_limits = {
        "monthly_income": 1_000_000.0,
        "monthly_expenses": 1_000_000.0,
        "total_debt": 10_000_000.0,
        "credit_limit": 10_000_000.0,
        "current_balance": 10_000_000.0,
    }

    for field, max_val in amount_limits.items():
        if field not in financial_data:
            errors.append(f"Missing required field: '{field}'.")
            continue

        raw_val = financial_data[field]
        if isinstance(raw_val, bool):
            errors.append(f"'{field}' must be a number.")
            continue

        try:
            num = float(raw_val)
        except (TypeError, ValueError):
            errors.append(f"'{field}' must be a valid number.")
            continue

        if not math.isfinite(num):
            errors.append(f"'{field}' must be a finite number.")
        elif num < 0:
            errors.append(f"'{field}' cannot be negative.")
        elif num > max_val:
            errors.append(f"'{field}' exceeds realistic maximum of {max_val:.2f}.")

    optional_amount_limits = {
        "housing_payment": 1_000_000.0,
        "loan_payments": 1_000_000.0,
        "card_balance": 10_000_000.0,
        "card_min_payment": 1_000_000.0,
    }
    for field, max_val in optional_amount_limits.items():
        if field in financial_data:
            _validate_non_negative_number(financial_data[field], max_val, field, errors)

    if "income_type" in financial_data:
        inc_type = financial_data["income_type"]
        if not isinstance(inc_type, str) or inc_type.strip().lower() not in ALLOWED_INCOME_TYPES:
            errors.append("'income_type' must be salaried, contract, or self_employed.")

    if "payment_records" in financial_data:
        pay_recs = financial_data["payment_records"]
        if not isinstance(pay_recs, list):
            errors.append("'payment_records' must be a list.")
        else:
            for idx, status in enumerate(pay_recs, start=1):
                if (
                    not isinstance(status, str)
                    or status.strip().upper() not in ALLOWED_PAYMENT_STATUSES
                ):
                    errors.append(
                        f"Payment record {idx} must be one of: {', '.join(ALLOWED_PAYMENT_STATUSES)}."
                    )

    # Validate accounts list including hrm22's opened/closed ISO date contract
    if "accounts" not in financial_data:
        errors.append("Missing required field: 'accounts'.")
    elif not isinstance(financial_data["accounts"], list):
        errors.append("'accounts' must be a list.")
    else:
        for idx, account in enumerate(financial_data["accounts"], start=1):
            if not isinstance(account, dict):
                errors.append(f"Account {idx} must be a dictionary.")
                continue

            name = account.get("name")
            if not isinstance(name, str) or not name.strip():
                errors.append(f"Account {idx} must have a non-empty name.")

            for acc_field, acc_max in (
                ("credit_limit", 10_000_000.0),
                ("current_balance", 10_000_000.0),
            ):
                if acc_field not in account:
                    errors.append(f"Account {idx} is missing '{acc_field}'.")
                    continue
                _validate_non_negative_number(
                    account[acc_field], acc_max, f"Account {idx} '{acc_field}'", errors
                )

            for alias_field, alias_max in (("balance", 10_000_000.0), ("limit", 10_000_000.0)):
                if alias_field in account:
                    _validate_non_negative_number(
                        account[alias_field], alias_max, f"Account {idx} '{alias_field}'", errors
                    )

            if "type" in account and (
                not isinstance(account["type"], str) or not account["type"].strip()
            ):
                errors.append(f"Account {idx} 'type' must be a non-empty string.")

            if "status" in account:
                status_val = account["status"]
                if (
                    not isinstance(status_val, str)
                    or status_val.strip().lower() not in ALLOWED_ACCOUNT_STATUSES
                ):
                    errors.append(f"Account {idx} 'status' must be 'open' or 'closed'.")

            if "opened" not in account:
                errors.append(f"Account {idx} is missing 'opened'.")
                opened_parsed = None
            else:
                opened_parsed = _parse_iso_date_strict(account["opened"])
                if opened_parsed is None:
                    errors.append(f"Account {idx} 'opened' must be a valid YYYY-MM-DD date.")

            if "closed" not in account:
                errors.append(f"Account {idx} is missing 'closed'.")
            elif account["closed"] is not None:
                closed_parsed = _parse_iso_date_strict(account["closed"])
                if closed_parsed is None:
                    errors.append(f"Account {idx} 'closed' must be YYYY-MM-DD or None.")
                elif opened_parsed is not None and closed_parsed < opened_parsed:
                    errors.append(
                        f"Account {idx} 'closed' date cannot be earlier than 'opened' date."
                    )

    # Older untyped payloads provide only a general credit balance.
    if not errors and "card_balance" in financial_data and financial_data["accounts"]:
        try:
            check_card_total(financial_data["card_balance"], financial_data["accounts"])
            check_account_details(financial_data["accounts"], date.today(), financial_data["credit_limit"])
        except ValueError as exc:
            errors.append(str(exc))

    return errors
