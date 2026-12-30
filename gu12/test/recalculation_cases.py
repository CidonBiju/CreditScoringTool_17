"""A fresh fictional applicant for each #18 test. No saved customer data."""

from ingestion.credit_applicant import CreditApplicant


def applicant(balance=600, last_payment="LATE_30"):
    # Consistency 90, DTI 60 and utilisation 60% for the default example.
    return CreditApplicant(
        "APP-0018", "Example Person", 35, monthly_income=3000,
        housing_payment=1200, loan_payments=570, card_balance=balance, card_min_payment=30,
        accounts=[{"id": "C1", "type": "credit_card", "status": "open", "balance": balance,
                   "limit": 1000, "opened": "2020-01-01", "closed": None}],
        payment_records=["ON_TIME"] * 4 + [last_payment],
        score_history=[{"month": "2025-12", "score": 501}],
    )
