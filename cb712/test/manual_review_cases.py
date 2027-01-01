"""Synthetic inputs and expected manual-review reasons."""

from .validation_cases import loan

SCORE = "Credit score must be an integer from 300 to 850."
AMOUNT = "Loan amount must be a positive finite number."
CUTOFF = "Credit score is at a risk classification cutoff."
CATEGORY = "Risk category is missing or unrecognised."
HIGH = "Applicant is classified as High Risk."
PROFILE = "Metrics profile is missing or invalid."
ISSUES = "Metrics profile reports data issues."
THIN = "Credit history is flagged as a thin file."
MISSING_UTIL = "Overall credit utilisation is missing."
UNKNOWN_UTIL = "Overall credit utilisation is unknown."
INVALID_UTIL = "Overall credit utilisation is invalid."
INVALID_COUNT = "Over-limit account count is invalid."
OVER_LIMIT = "At least one credit account is over its limit."


def application(**changes):
    return {
        "credit_score": 750, "risk_category": "Prime",
        "metrics_profile": profile(), "loan_request": loan(), **changes,
    }


def profile(utilisation=25, over_limit=0, **changes):
    return {
        "dti": 20,
        "payment_history": {"severe_events": 0},
        "overall_utilisation": {
            "utilisation": utilisation, "over_limit_accounts": over_limit,
        },
        **changes,
    }
