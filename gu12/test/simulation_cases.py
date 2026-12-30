"""Fictional #12 applicants with a known 90% payment consistency."""

from ingestion.credit_applicant import CreditApplicant


def card(identifier, balance, limit):
    return {"id": identifier, "type": "credit_card", "balance": balance, "limit": limit,
            "status": "open", "opened": "2020-01-01", "closed": None}


def applicant(*cards, minimum=30):
    accounts = list(cards) or [card("C1", 600, 1000)]
    return CreditApplicant(
        "APP-0012", "Example Person", 35, monthly_income=3000, housing_payment=1200,
        loan_payments=570, card_balance=sum(item["balance"] for item in accounts),
        card_min_payment=minimum, accounts=accounts, payment_records=["ON_TIME"] * 4 + ["LATE_30"],
        score_history=[{"month": "2025-12", "score": 501}],
    )
