import unittest

from ingestion.credit_applicant import CreditApplicant
from metrics.financial_metrics import build_metrics_profile

TODAY = "2026-11-01"
KEYS = {"dti", "overall_utilisation", "card_utilisation", "credit_history_age",
        "recent_activity", "payment_history", "delinquency",
        "negative_records", "thin_file", "completeness", "data_issues"}


def account(acc_id, kind, balance, limit, opened):
    return {"id": acc_id, "type": kind, "balance": balance, "limit": limit,
            "status": "open", "opened": opened, "closed": None}


ACCOUNTS = [account("C1", "credit_card", 500, 2000, "2019-01-01"),
            account("L1", "personal_loan", 3000, 5000, "2021-06-01"),
            account("C2", "store_card", 100, 500, "2023-01-01")]
BAD_ACCOUNTS = [account("C1", "credit_card", 100, 0, "2025-01-01")]


def applicant(**changes):
    data = {"applicant_id": "A1", "name": "Test", "age": 30,
            "monthly_income": 3000.0, "housing_payment": 800.0,
            "loan_payments": 200.0, "card_balance": 600.0,
            "card_min_payment": 20.0, "accounts": ACCOUNTS,
            "payment_records": ["ON_TIME"] * 24,
            "public_records": [{"type": "CCJ", "date": "2022-03-01",
                                "satisfied": True}],
            "searches": [{"date": "2026-10-01", "kind": "hard"}]}
    data.update(changes)
    return CreditApplicant(**data)


def profile(**changes):
    return build_metrics_profile(applicant(**changes), TODAY)


# Concolic testing: start from one concrete input, record its path
# condition, negate one condition, solve for a new input, and repeat
# until every branch has been explored.
# Each row: (iteration, condition negated, changes, expected issue count,
# expected completeness, expected thin_file).
ITERATIONS = [
    (1, "none (initial concrete input)", {}, 0, "COMPLETE", False),
    (2, "R != [] -> R = []", {"payment_records": []}, 1, "PARTIAL", False),
    (3, "not E(R) -> E(R)", {"payment_records": ["PAID"]}, 1, "PARTIAL",
     False),
    (4, "I != None -> I = None", {"monthly_income": None}, 1, "PARTIAL",
     False),
    (5, "not E(I) -> E(I)", {"monthly_income": -1}, 1, "PARTIAL", False),
    (6, "A != [] -> A = []", {"accounts": []}, 1, "PARTIAL", True),
    (7, "not E(A) -> E(A)", {"accounts": BAD_ACCOUNTS}, 1, "PARTIAL", True),
    (8, "not E(S) -> E(S)", {"searches": [{"date": "2026-10-01",
                                          "kind": "x"}]}, 1, "PARTIAL",
     False),
    (9, "not E(Q) -> E(Q)", {"public_records": [{"type": "X",
                                                "date": "2024-01-01"}]},
     1, "PARTIAL", False),
    (10, "N <= 2 -> N > 2",
     {"monthly_income": None, "accounts": [], "payment_records": []},
     3, "INSUFFICIENT", True),
    (11, "history not thin -> history thin", {"accounts": ACCOUNTS[:1]},
     0, "COMPLETE", True),
]


class TestMetricsProfileConcolic(unittest.TestCase):


    # Concolic testing: each new input returns the expected result
    def test_iterations(self):
        for step, negated, changes, issues, completeness, thin in ITERATIONS:
            with self.subTest(iteration=step, negated=negated):
                result = profile(**changes)
                self.assertEqual(len(result["data_issues"]), issues)
                self.assertEqual(result["completeness"], completeness)
                self.assertEqual(result["thin_file"], thin)

    # Concolic testing: applicant None -> ValueError
    def test_error_iteration(self):
        with self.assertRaises(ValueError):
            build_metrics_profile(None, TODAY)


if __name__ == "__main__":
    unittest.main()
