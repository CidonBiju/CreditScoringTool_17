"""Run python -m gu12.demo_score_simulation to compare two fictional payoffs."""

from ingestion.credit_applicant import CreditApplicant
from scoring.credit_scoring import simulate_card_payoff


def main():
    accounts = [
        {"id": key, "balance": balance, "limit": limit, "type": "credit_card",
         "status": "open", "opened": "2020-01-01", "closed": None}
        for key, balance, limit in (("A", 400, 600), ("B", 200, 400))
    ]
    person = CreditApplicant(
        "APP-0012", "Example Person", 35, monthly_income=3000, housing_payment=1200,
        loan_payments=570, card_balance=600, card_min_payment=30, accounts=accounts,
        payment_records=["ON_TIME"] * 4 + ["LATE_30"],
    )
    print("Conservative profile | Cards stay open | Minimum scales with remaining debt")
    for account in person.accounts:
        result = simulate_card_payoff(person, account["id"])
        print(f"Pay off {account['id']} (GBP {account['balance']}) | "
              f"Current {result['current_score']} | Simulated {result['simulated_score']} | "
              f"Change {result['change']:+d}")
    print(f"Original total GBP {person.card_balance} | Minimum GBP {person.card_min_payment}")


if __name__ == "__main__":
    main()
