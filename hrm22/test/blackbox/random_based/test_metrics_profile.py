import random
import unittest
from datetime import date, timedelta

from ingestion.credit_applicant import CreditApplicant
from metrics.financial_metrics import build_metrics_profile

SEED = 0
RUNS = 500
TODAY = date(2026, 11, 1)
KEYS = {"dti", "overall_utilisation", "card_utilisation", "credit_history_age",
        "recent_activity", "payment_history", "delinquency",
        "negative_records", "thin_file", "completeness", "data_issues"}
CODES = ["ON_TIME", "LATE_30", "LATE_60", "LATE_90", "MISSED", "DEFAULT",
         "NO_PAYMENT_DUE", "PAID"]


class TestMetricsProfileRandom(unittest.TestCase):


    def setUp(self):
        self.rng = random.Random(SEED)

    def random_day(self, low, high):
        return TODAY - timedelta(days=self.rng.randint(low, high))

    def random_applicant(self):
        rng = self.rng
        accounts = [{"id": f"A{i}",
                     "type": rng.choice(["credit_card", "store_card",
                                         "personal_loan"]),
                     "balance": rng.randint(-100, 3000),
                     "limit": rng.randint(-1, 3000),
                     "status": rng.choice(["open", "closed"]),
                     "opened": self.random_day(-30, 4000),
                     "closed": None} for i in range(rng.randint(0, 5))]
        return CreditApplicant(
            "A1", "Test", 30,
            monthly_income=rng.choice([None, 0, rng.uniform(1, 9000)]),
            income_type=rng.choice(["salaried", "contract", "freelance"]),
            housing_payment=rng.uniform(0, 2000),
            accounts=accounts,
            payment_records=[rng.choice(CODES)
                             for _ in range(rng.randint(0, 30))],
            public_records=[{"type": rng.choice(["CCJ", "IVA", "ARREARS"]),
                             "date": self.random_day(-30, 3000)}
                            for _ in range(rng.randint(0, 3))],
            searches=[{"date": self.random_day(-30, 600),
                       "kind": rng.choice(["hard", "soft", "medium"])}
                      for _ in range(rng.randint(0, 4))])

    # Random testing: never crashes and always returns every key
    def test_never_crashes(self):
        for _ in range(RUNS):
            result = build_metrics_profile(self.random_applicant(), TODAY)
            self.assertEqual(set(result), KEYS)

    # Random testing: completeness matches the number of issues
    def test_completeness_matches_issues(self):
        for _ in range(RUNS):
            result = build_metrics_profile(self.random_applicant(), TODAY)
            issues = len(result["data_issues"])
            expected = ("COMPLETE" if issues == 0 else
                        "PARTIAL" if issues <= 2 else "INSUFFICIENT")
            self.assertEqual(result["completeness"], expected)

    # Random testing: no credit history result means a thin file
    def test_thin_when_no_history(self):
        for _ in range(RUNS):
            result = build_metrics_profile(self.random_applicant(), TODAY)
            if result["credit_history_age"] is None:
                self.assertTrue(result["thin_file"])

    # Random testing: every None income gives the "income missing" issue
    def test_income_missing_issue(self):
        for _ in range(RUNS):
            person = self.random_applicant()
            result = build_metrics_profile(person, TODAY)
            if person.monthly_income is None:
                self.assertIn("income missing", result["data_issues"])
                self.assertIsNone(result["dti"])


if __name__ == "__main__":
    unittest.main()
