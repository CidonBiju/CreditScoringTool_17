"""Module 4 - Risk Assessment & Decisioning.

Owner: Cidon. User stories US-M4-01 to US-M4-09.

Turns the final credit score and metrics into a lending decision.
"""

from decimal import Decimal, ROUND_DOWN, ROUND_HALF_UP


def classify_risk_category(credit_score: int,
                           metrics_profile: dict) -> str:
    """US-M4-01: Classify the applicant into a lending risk category.

    Args:
        credit_score: Final credit score (300 to 850).
        metrics_profile: The profile from build_metrics_profile(), containing
            dti, overall_utilisation.utilisation and payment_history.severe_events.

    Returns:
        "Prime", "Near Prime", "Subprime" or "High Risk".

    Raises:
        ValueError: If the score or a required metric is missing or invalid.
    """
    if type(credit_score) is not int or credit_score not in range(300, 851):
        raise ValueError("Credit score must be an integer from 300 to 850.")

    try:
        dti = metrics_profile["dti"]
        utilisation = metrics_profile["overall_utilisation"]["utilisation"]
        severe_events = metrics_profile["payment_history"]["severe_events"]
    except (KeyError, TypeError) as error:
        raise ValueError("The metrics profile is missing a required value.") from error

    if type(dti) not in (int, float) or not 0 <= dti <= 100:
        raise ValueError("DTI must be a percentage from 0 to 100.")
    if utilisation is not None:
        if type(utilisation) not in (int, float) or not 0 <= utilisation <= 100:
            raise ValueError("Utilisation must be a percentage from 0 to 100 or None.")
    if type(severe_events) is not int or severe_events < 0:
        raise ValueError("Severe payment events must be a non-negative integer.")

    if severe_events >= 1 or dti >= 60 or credit_score < 600:
        return "High Risk"

    warnings = 0
    if dti >= 40:
        warnings += 1
    if utilisation is not None and utilisation >= 75:
        warnings += 1

    if warnings == 2:
        return "High Risk"
    if credit_score < 650 and warnings == 1:
        return "High Risk"
    if credit_score < 700:
        return "Subprime"
    if warnings == 1 or utilisation is None:
        return "Near Prime"
    return "Prime"


def validate_application(
    credit_score: object,
    loan_request: object,
) -> list[str]:
    """US-M4-02: Validate the score and loan application before assessment.

    Args:
        credit_score: Final integer credit score from 300 to 850.
        loan_request: Dict with a positive finite GBP "amount", a positive
            integer "term_months", and a non-blank string "purpose".

    Returns:
        A list of error messages in field order. An empty list means the
        inputs are valid. Malformed inputs are reported as list entries.
    """
    errors = []
    if type(credit_score) is not int or credit_score not in range(300, 851):
        errors.append("Credit score must be an integer from 300 to 850.")

    if not isinstance(loan_request, dict):
        errors.append("Loan request must be a dictionary.")
        return errors

    amount = loan_request.get("amount")
    if type(amount) not in (int, float) or not 0 < amount < float("inf"):
        errors.append("Loan amount must be a positive finite number.")

    term_months = loan_request.get("term_months")
    if type(term_months) is not int or term_months <= 0:
        errors.append("Loan term must be a positive integer in months.")

    purpose = loan_request.get("purpose")
    if not isinstance(purpose, str) or not purpose.strip():
        errors.append("Loan purpose must be a non-blank string.")

    return errors


def requires_manual_review(credit_score: int, risk_category: str,
                           metrics_profile: dict,
                           loan_request: dict) -> tuple[bool, list[str]]:
    """US-M4-03: Identify applications that need a manual review.

    Args:
        credit_score: Final credit score.
        risk_category: Result of classify_risk_category().
        metrics_profile: The profile from build_metrics_profile().
        loan_request: The loan request dict.

    Returns:
        (True/False, list of reasons for review), in validation, score,
        category and metrics order. A missing profile is itself a reason.
    """
    reasons = validate_application(credit_score, loan_request)
    if type(credit_score) is int and credit_score in (600, 650, 700):
        reasons.append("Credit score is at a risk classification cutoff.")

    if risk_category not in ("Prime", "Near Prime", "Subprime", "High Risk"):
        reasons.append("Risk category is missing or unrecognised.")
    elif risk_category == "High Risk":
        reasons.append("Applicant is classified as High Risk.")

    if not isinstance(metrics_profile, dict):
        reasons.append("Metrics profile is missing or invalid.")
        return True, reasons

    if metrics_profile.get("data_issues"):
        reasons.append("Metrics profile reports data issues.")
    if metrics_profile.get("thin_file") is True:
        reasons.append("Credit history is flagged as a thin file.")

    overall_utilisation = metrics_profile.get("overall_utilisation")
    if not isinstance(overall_utilisation, dict):
        reasons.append("Overall credit utilisation is missing.")
    else:
        if "utilisation" not in overall_utilisation:
            reasons.append("Overall credit utilisation is missing.")
        else:
            utilisation = overall_utilisation["utilisation"]
            if utilisation is None:
                reasons.append("Overall credit utilisation is unknown.")
            elif type(utilisation) not in (int, float) or not 0 <= utilisation <= 100:
                reasons.append("Overall credit utilisation is invalid.")

        over_limit = overall_utilisation.get("over_limit_accounts", 0)
        if type(over_limit) is not int or over_limit < 0:
            reasons.append("Over-limit account count is invalid.")
        elif over_limit > 0:
            reasons.append("At least one credit account is over its limit.")

    return bool(reasons), reasons


def calculate_max_loan_amount(risk_category: str, monthly_income: float,
                              dti: float) -> float:
    """US-M4-04: Calculate the maximum recommended loan amount.

    Args:
        risk_category: Result of classify_risk_category().
        monthly_income: Gross monthly income in GBP.
        dti: Debt-to-Income ratio from Module 2 (0 to 100).

    Returns:
        Coursework limit in GBP, rounded down to pennies. Zero means
        no recommendation. This estimate excludes term and interest.

    Raises:
        ValueError: For unknown categories, invalid income or invalid DTI.
    """
    if type(risk_category) is not str or risk_category not in (
            "Prime", "Near Prime", "Subprime", "High Risk"):
        raise ValueError("Unknown risk category.")
    if type(monthly_income) not in (int, float) or not 0 < monthly_income < float("inf"):
        raise ValueError("Monthly income must be a positive finite number.")
    if type(dti) not in (int, float) or not 0 <= dti <= 100:
        raise ValueError("DTI must be a percentage from 0 to 100.")

    # Reuse the warning and high-risk thresholds from US-M4-01.
    if risk_category == "High Risk" or dti >= 60:
        return 0.0
    if risk_category == "Prime":
        months, cap = 12, 50000
    elif risk_category == "Near Prime":
        months, cap = 8, 30000
    else:
        months, cap = 4, 10000
    if dti >= 40:
        months //= 2

    amount = Decimal(str(monthly_income)) * months
    if amount < 500:
        return 0.0
    if amount >= cap:
        return float(cap)
    return float(amount.quantize(Decimal("0.01"), rounding=ROUND_DOWN))


def recommend_interest_rate(risk_category: str, loan_amount: float,
                            term_months: int) -> float:
    """US-M4-05: Recommend an interest rate for the loan.

    Args:
        risk_category: Result of classify_risk_category().
        loan_amount: Requested loan amount in GBP.
        term_months: Loan term in months.

    Returns:
        Indicative annual percentage, e.g. 5.0 means 5%. A rate is not
        an offer. US-M4-04 still gives High Risk a zero borrowing limit.

    Raises:
        ValueError: For an unknown risk tier, a non-positive or non-finite
            amount, or a term other than a positive integer.
    """
    if type(risk_category) is not str or risk_category not in (
            "Prime", "Near Prime", "Subprime", "High Risk"):
        raise ValueError("Unknown risk category.")
    if type(loan_amount) not in (int, float) or not 0 < loan_amount < float("inf"):
        raise ValueError("Loan amount must be a positive finite number.")
    if type(term_months) is not int or term_months <= 0:
        raise ValueError("Loan term must be a positive integer in months.")

    # Illustrative coursework rates in basis points (100 bp = 1 percentage point).
    if risk_category == "Prime":
        basis_points = 500
    elif risk_category == "Near Prime":
        basis_points = 800
    elif risk_category == "Subprime":
        basis_points = 1300
    else:
        basis_points = 2000

    if loan_amount >= 25000:
        basis_points += 100
    elif loan_amount >= 10000:
        basis_points += 50

    if term_months > 60:
        basis_points += 150
    elif term_months > 36:
        basis_points += 75

    return basis_points / 100


def calculate_monthly_repayment(amount: float, annual_rate: float, term_months: int) -> float:
    """Equal end-of-month payments at a fixed nominal annual percentage rate."""
    if type(amount) not in (int, float) or not 0.01 <= amount < float("inf"):
        raise ValueError("Loan amount must be finite and at least one penny.")
    if type(annual_rate) not in (int, float) or not 0 <= annual_rate < float("inf"):
        raise ValueError("Annual interest rate must be finite and non-negative.")
    if type(term_months) is not int or term_months <= 0:
        raise ValueError("Loan term must be a positive integer in months.")

    principal = Decimal(str(amount))
    rate = Decimal(str(annual_rate)) / 1200
    if 1 + rate == 1:  # Zero or too small to affect the payment at this precision.
        payment = principal / term_months
    else:
        payment = principal * rate / (1 - (1 + rate) ** -term_months)
    return float(max(Decimal("0.01"), payment.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)))


def assess_repayment_affordability(monthly_repayment: float,
                                   monthly_income: float,
                                   existing_commitments: float) -> dict:
    """US-M4-06: Check whether the monthly repayment is affordable.

    Args:
        monthly_repayment: Proposed monthly loan repayment in GBP.
        monthly_income: Gross monthly income in GBP.
        existing_commitments: Current monthly debt payments in GBP.

    Returns:
        {"affordable": bool, "repayment_ratio": float, "reason": str}
        The ratio is total monthly debt payments as a percentage of gross
        income, including the new payment once. It can exceed 100%.

    Raises:
        ValueError: For invalid monetary inputs or an unrepresentable ratio.
    """
    if type(monthly_repayment) not in (int, float) or not 0 < monthly_repayment < float("inf"):
        raise ValueError("Monthly repayment must be a positive finite number.")
    if type(monthly_income) not in (int, float) or not 0 < monthly_income < float("inf"):
        raise ValueError("Monthly income must be a positive finite number.")
    if type(existing_commitments) not in (int, float) or not 0 <= existing_commitments < float("inf"):
        raise ValueError("Existing commitments must be finite and non-negative.")

    # Compare before rounding so a penny can change the outcome at a boundary.
    income = Decimal(str(monthly_income))
    current = Decimal(str(existing_commitments))
    total = current + Decimal(str(monthly_repayment))
    percent = total * 100 / income
    ratio = float(percent)
    if ratio == float("inf"):
        raise ValueError("Repayment ratio is too large to represent.")

    # Use the same warning and high-risk bands as US-M4-01.
    if current >= income:
        reason = "Existing commitments already use all monthly income or more."
    elif total >= income:
        reason = "The proposed repayment leaves no income after debt payments."
    elif percent >= 60:
        reason = "Total debt payments would use at least 60% of monthly income."
    elif percent >= 40:
        reason = "Total debt payments would use at least 40% of monthly income."
    else:
        reason = "Total debt payments stay below 40% of monthly income."

    return {"affordable": percent < 40, "repayment_ratio": ratio, "reason": reason}


def assess_monthly_budget(monthly_repayment: float, monthly_income: float,
                          existing_commitments: float, monthly_expenses: float) -> dict:
    """Apply the debt ratio and separately require a positive cash surplus."""
    if type(monthly_expenses) not in (float, int) or not 0 <= monthly_expenses < float("inf"):
        raise ValueError("Living expenses must be finite and non-negative.")
    result = assess_repayment_affordability(monthly_repayment, monthly_income, existing_commitments)
    outgoings = (Decimal(str(existing_commitments)) + Decimal(str(monthly_repayment))
                 + Decimal(str(monthly_expenses)))
    if result["affordable"] and outgoings >= Decimal(str(monthly_income)):
        result["affordable"] = False
        result["reason"] = "No income remains after living expenses, commitments and repayment."
    return result


def assess_loan_request_suitability(requested_amount: float,
                                    max_loan_amount: float,
                                    affordability: dict) -> dict:
    """US-M4-07: Check the requested amount against limits and capacity.

    Args:
        requested_amount: Amount the applicant asked for in GBP.
        max_loan_amount: Result of calculate_max_loan_amount().
        affordability: Result of assess_repayment_affordability().

    Returns:
        {"suitable": bool, "suggested_amount": float or None,
         "reason": str}

        A suggested amount is a ceiling for reassessment, never an offer.
        An unaffordable payment alone cannot establish a safe principal.

    Raises:
        ValueError: For invalid amounts or a missing/non-boolean assessment.
    """
    if type(requested_amount) not in (int, float) or not 0 < requested_amount < float("inf"):
        raise ValueError("Requested amount must be a positive finite number.")
    if type(max_loan_amount) not in (int, float) or not 0 <= max_loan_amount < float("inf"):
        raise ValueError("Loan limit must be finite and non-negative.")
    if not isinstance(affordability, dict) or type(affordability.get("affordable")) is not bool:
        raise ValueError("A boolean affordability assessment is required.")

    suggested = None
    suitable = False
    if max_loan_amount == 0:
        reason = "No borrowing limit is available."
    elif not affordability["affordable"]:
        reason = "Repayment is unaffordable. Reassess a smaller request."
        if requested_amount > max_loan_amount:
            reason += " Request also exceeds the borrowing limit."
    elif requested_amount > max_loan_amount:
        suggested = max_loan_amount
        reason = "Request exceeds the borrowing limit. Recheck repayment at the suggested amount."
    else:
        suitable = True
        reason = "Request is within the borrowing limit and repayment is affordable."

    return {"suitable": suitable, "suggested_amount": suggested, "reason": reason}


def make_lending_decision(risk_category: str, affordability: dict,
                          suitability: dict, manual_review: tuple) -> str:
    """US-M4-08: Approve, reject or refer the loan application.

    Args:
        risk_category: Result of classify_risk_category().
        affordability: Result of assess_repayment_affordability().
        suitability: Result of assess_loan_request_suitability().
        manual_review: Result of requires_manual_review().

    Returns:
        "APPROVE", "REJECT" or "REFER". Manual review takes priority.

    Raises:
        ValueError: For an unknown category, malformed decision flags or
            a review flag inconsistent with the presence of reasons.
    """
    # Validate the fields used for routing before interpreting any result.
    if type(risk_category) is not str or risk_category not in (
            "Prime", "Near Prime", "Subprime", "High Risk"):
        raise ValueError("Unknown risk category.")
    if not isinstance(affordability, dict) or type(affordability.get("affordable")) is not bool:
        raise ValueError("A boolean affordability assessment is required.")
    if not isinstance(suitability, dict) or type(suitability.get("suitable")) is not bool:
        raise ValueError("A boolean suitability assessment is required.")
    if not isinstance(manual_review, tuple) or len(manual_review) != 2:
        raise ValueError("Expected a review flag and a list of reasons.")
    required, reasons = manual_review
    if type(required) is not bool or not isinstance(reasons, list):
        raise ValueError("Invalid manual review result.")
    if required != bool(reasons):
        raise ValueError("Review flag and reasons disagree.")

    # US-M4-03 flags unreliable inputs and High Risk for a human decision.
    if required or risk_category == "High Risk":
        return "REFER"
    if not affordability["affordable"] or not suitability["suitable"]:
        return "REJECT"
    return "APPROVE"


def generate_decision_summary(decision: str, loan_terms: dict,
                              reasons: list) -> str:
    """US-M4-09: Explain the decision and show recommended terms on approval.

    Use the outcome from make_lending_decision and a non-empty list of
    reasons. Rejections and referrals ignore any provisional terms.
    Raise ValueError for invalid inputs or incomplete approval terms.
    """
    if decision not in ("APPROVE", "REJECT", "REFER"):
        raise ValueError("Unknown lending decision.")
    if not isinstance(reasons, list) or not reasons:
        raise ValueError("Supply at least one reason.")
    if not all(isinstance(reason, str) and reason.strip() for reason in reasons):
        raise ValueError("Every reason must be non-blank text.")

    # Keep each explanation on a single bullet, including pasted multi-line text.
    bullets = "\n".join("- " + " ".join(reason.split()) for reason in reasons)
    summary = f"Decision: {decision}\nReasons:\n{bullets}"
    if decision == "REJECT":
        return summary + "\nNo loan offered."
    if decision == "REFER":
        return summary + "\nManual review required before any offer."

    if not isinstance(loan_terms, dict):
        raise ValueError("Approval requires loan terms.")
    amount = loan_terms.get("amount")
    rate = loan_terms.get("interest_rate")
    months = loan_terms.get("term_months")
    if type(amount) not in (int, float) or not 0.01 <= amount < float("inf"):
        raise ValueError("Loan amount must be finite and at least one penny.")
    if type(rate) not in (int, float) or not 0 <= rate < float("inf"):
        raise ValueError("Annual interest rate must be finite and non-negative.")
    if type(months) is not int or months <= 0:
        raise ValueError("Loan term must be a positive integer in months.")

    return (f"{summary}\nRecommended loan terms\n"
            f"Amount: GBP {amount:,.2f}\n"
            f"Annual interest rate: {rate:.2f}%\n"
            f"Term (months): {months}")
