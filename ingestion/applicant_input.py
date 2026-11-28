"""Module 1 - Data Ingestion & Storage: text-based input and validation.

Owner: Ashvin. User stories US-M1-01 to US-M1-04.
"""

from ingestion.credit_applicant import CreditApplicant
import re

def create_applicant_profile(existing_ids: list) -> CreditApplicant:
    """US-M1-01: Capture a new applicant's name, ID and age via text prompts.

    Handles format checking, duplicate ID prevention and retry/fallback
    when the user enters invalid values.

    Args:
        existing_ids: IDs already used, to prevent duplicates.

    Returns:
        A new CreditApplicant with name, ID and age filled in.
    """
    raise NotImplementedError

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


def input_financial_data() -> dict:
    """US-M1-03: Collect debts, incomes and credit limits in a text loop.

    Converts typed text to numbers in real time and re-prompts on
    conversion errors until the user finishes.

    Returns:
        A dict of the entered financial data.
    """



def validate_financial_data(financial_data: dict) -> list:
    """US-M1-04: Validate all financial inputs.

    Rejects negative values, missing fields, unrealistic amounts and
    values that cannot be parsed as numbers.

    Args:
        financial_data: The dict returned by input_financial_data().

    Returns:
        A list of error messages; an empty list means the data is valid.
    """

