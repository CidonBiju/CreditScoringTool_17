"""#15: verify the same applicant history in the #13 chart and alert."""

import unittest
from datetime import date
from unittest.mock import patch

from ingestion.credit_applicant import CreditApplicant
from metrics.financial_metrics import (
    calculate_dti, calculate_overall_utilisation, evaluate_payment_history,
)
from scoring.credit_scoring import (
    apply_weighting_profile, check_score_drop_alert, format_score_history,
)


class ApplicantAlerts(unittest.TestCase):
    @patch("scoring.credit_scoring.date")
    def test_conservative_scores_either_side_of_threshold(self, clock):
        clock.today.return_value = date(2026, 1, 15)
        for balance, expected_old in ((455, 650), (450, 651)):
            with self.subTest(december_balance=balance):
                applicant = CreditApplicant("APP-0015", "Example Applicant", 32, monthly_income=3000,
                                            housing_payment=1200, loan_payments=570, card_min_payment=30,
                                            payment_records=["ON_TIME"] * 4 + ["LATE_30"])
                for month, amount in (("2026-01", 600), ("2025-12", balance)):
                    cards = [{"id": "C1", "type": "credit_card", "status": "open",
                              "limit": 1000, "balance": amount}]
                    metrics = {
                        "dti": calculate_dti(applicant.monthly_income, applicant.income_type,
                                             applicant.housing_payment, applicant.loan_payments,
                                             amount, applicant.card_min_payment),
                        "payment_history": evaluate_payment_history(applicant.payment_records),
                        "overall_utilisation": calculate_overall_utilisation(cards),
                    }
                    score = apply_weighting_profile(metrics, "Conservative")["score"]
                    applicant.score_history.append({"month": month, "score": score})

                history = applicant.score_history
                chart = format_score_history(history, 2).splitlines()
                self.assertTrue(chart[1].startswith(f"2025-12 | {expected_old} |"))
                self.assertTrue(chart[2].startswith("2026-01 | 630 |"))
                alert = check_score_drop_alert(history)
                if expected_old == 650:
                    self.assertEqual(alert, "")
                else:
                    self.assertIn("21 points from 651 (2025-12) to 630 (2026-01)", alert)

    @patch("scoring.credit_scoring.date")
    def test_chart_gap_suppresses_alert(self, clock):
        clock.today.return_value = date(2026, 1, 15)
        applicant = CreditApplicant("APP-0016", "Second Applicant", 41, score_history=[
            {"month": "2026-01", "score": 630}, {"month": "2025-11", "score": 720},
        ])
        self.assertIn("2025-12 | No score", format_score_history(applicant.score_history, 3))
        self.assertEqual(check_score_drop_alert(applicant.score_history), "")

    def test_new_applicant_has_no_warning(self):
        applicant = CreditApplicant("APP-0017", "New Applicant", 25)
        self.assertEqual(format_score_history(applicant.score_history), "No scores in this period.")
        self.assertEqual(check_score_drop_alert(applicant.score_history), "")
