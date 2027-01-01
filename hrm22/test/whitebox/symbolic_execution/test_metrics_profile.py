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


# Symbolic input: applicant P with income I, accounts A, searches S,
# payment records R and public records Q. E(x) means the metric
# function raises on x. N = number of issues. Each row is one feasible
# path: (path id, path condition, changes to a valid applicant,
# expected data_issues, expected completeness).
INVALID_SEARCH = [{"date": "2026-10-01", "kind": "medium"}]
INVALID_PUBLIC = [{"type": "ARREARS", "date": "2024-01-01"}]

PATHS = [
    ("P2", "I valid, A valid, not E(S), R valid, not E(Q) -> N = 0", {},
     [], "COMPLETE"),
    ("P3", "I = None -> N = 1", {"monthly_income": None},
     ["income missing"], "PARTIAL"),
    ("P4", "I <= 0 -> E(I), N = 1", {"monthly_income": 0},
     ["income: monthly_income must be greater than 0"], "PARTIAL"),
    ("P5", "A = [] -> N = 1", {"accounts": []}, ["accounts missing"],
     "PARTIAL"),
    ("P6", "A != [] and E(A) and E(S) -> N = 2",
     {"accounts": BAD_ACCOUNTS, "searches": INVALID_SEARCH},
     ["accounts: no revolving account has a valid limit",
      "searches: unknown search kind: medium"], "PARTIAL"),
    ("P7", "R = [] -> N = 1", {"payment_records": []},
     ["payment records missing"], "PARTIAL"),
    ("P8", "R != [] and E(R) -> N = 1", {"payment_records": ["PAID"]},
     ["payment records: Unknown payment status: PAID"], "PARTIAL"),
    ("P9", "E(Q) -> N = 1", {"public_records": INVALID_PUBLIC},
     ["public records: unknown record type: ARREARS"], "PARTIAL"),
    ("P10", "I = None and A = [] and R = [] -> N = 3",
     {"monthly_income": None, "accounts": [], "payment_records": []},
     ["income missing", "accounts missing", "payment records missing"],
     "INSUFFICIENT"),
]


class TestMetricsProfileSymbolic(unittest.TestCase):


    # Symbolic execution: P1, applicant = None raises ValueError
    def test_error_path(self):
        with self.assertRaises(ValueError):
            build_metrics_profile(None, TODAY)

    # Symbolic execution: every value path gives the expected issues
    def test_value_paths(self):
        for path_id, condition, changes, issues, completeness in PATHS:
            with self.subTest(path=path_id, condition=condition):
                result = profile(**changes)
                self.assertEqual(result["data_issues"], issues)
                self.assertEqual(result["completeness"], completeness)


if __name__ == "__main__":
    unittest.main()
