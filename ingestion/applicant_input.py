"""Module 1 - Data Ingestion & Storage: text-based input and validation.

Owner: Ashvin. User stories US-M1-01 to US-M1-04.
"""

from ingestion.credit_applicant import CreditApplicant
import re
import math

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


def input_financial_data() -> dict:
    """US-M1-03: Collect debts, incomes and credit limits in a text loop.

    Converts typed text to numbers in real time and re-prompts on
    conversion errors until the user finishes.

    Returns:
        A dict of the entered financial data.
    """
    monthly_income = _prompt_amount("Enter monthly income (£): ")
    monthly_expenses = _prompt_amount("Enter monthly expenses (£): ")
    total_debt = _prompt_amount("Enter total existing debt (£): ")
    credit_limit = _prompt_amount("Enter total credit limit (£): ")
    current_balance = _prompt_amount("Enter current credit balance (£): ")

    # Optional text loop to record individual credit/debt accounts until 'done'
    accounts: list[dict] = []
    while True:
        label_raw = input("Enter account name to add (or 'done' to finish): ")
        label = " ".join(label_raw.strip().split()) if isinstance(label_raw, str) else ""

        if not label:
            print("Account name cannot be blank. Type 'done' to finish.")
            continue

        if label.lower() == "done":
            break

        acc_limit = _prompt_amount(f"Enter credit limit for {label} (£): ")
        acc_balance = _prompt_amount(f"Enter current balance for {label} (£): ")
        accounts.append(
            {
                "name": label,
                "credit_limit": acc_limit,
                "current_balance": acc_balance,
            }
        )

    return {
        "monthly_income": monthly_income,
        "monthly_expenses": monthly_expenses,
        "total_debt": total_debt,
        "credit_limit": credit_limit,
        "current_balance": current_balance,
        "accounts": accounts,
    }



def validate_financial_data(financial_data: dict) -> list:
    """US-M1-04: Validate all financial inputs.

    Rejects negative values, missing fields, unrealistic amounts and
    values that cannot be parsed as numbers.

    Args:
        financial_data: The dict returned by input_financial_data().

    Returns:
        A list of error messages; an empty list means the data is valid.
    """

