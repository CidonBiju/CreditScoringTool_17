"""Run python -m gu12.demo_score_recalculation from the project root."""

from ingestion.credit_applicant import CreditApplicant
from scoring.credit_scoring import recalculate_score


if __name__ == "__main__":
    person = CreditApplicant(
        "APP-0018", "Example Person", 35, monthly_income=3000,
        housing_payment=1200, loan_payments=570, card_balance=600, card_min_payment=30,
        accounts=[{"id": "C1", "type": "credit_card", "status": "open", "balance": 600,
                   "limit": 1000, "opened": "2020-01-01", "closed": None}],
        payment_records=["ON_TIME"] * 4 + ["LATE_30"],
    )
    print("Score recalculation | Fictional applicant APP-0018")
    for step, income, status in (
        ("Original file", 3000, "LATE_30"),
        ("Income updated", 6000, "LATE_30"),
        ("Payment corrected", 6000, "DEFAULT"),
    ):
        person.monthly_income = income
        person.payment_records[-1] = status
        result = recalculate_score(person)
        print(f"\n{step} | Monthly income GBP {income} | Payment {status}")
        print(f"{result['profile']} | Raw {result['raw_score']} | Final {result['score']}")
        for reason in result["cap_flags"]:
            print(reason)
