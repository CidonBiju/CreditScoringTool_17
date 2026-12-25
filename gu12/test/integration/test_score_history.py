"""#13: pass real metric and profile outputs through CreditApplicant."""

import unittest
from datetime import date
from unittest.mock import patch

from ingestion.credit_applicant import CreditApplicant
from metrics.financial_metrics import (
    calculate_dti, calculate_overall_utilisation, evaluate_payment_history,
)
from scoring.credit_scoring import apply_weighting_profile, format_score_history


class ApplicantHistory(unittest.TestCase):
    @patch("scoring.credit_scoring.date")
    def test_two_conservative_scores_across_a_year_boundary(self, clock):
        clock.today.return_value = date(2026, 1, 31)
        applicant = CreditApplicant("APP-0013", "Example Applicant", 32, monthly_income=3000,
                                    housing_payment=1200, loan_payments=570, card_min_payment=30,
                                    payment_records=["ON_TIME"] * 4 + ["LATE_30"])
        for month, balance in (("2026-01", 600), ("2025-12", 450)):
            cards = [{"id": "C1", "type": "credit_card", "limit": 1000,
                      "balance": balance, "status": "open"}]
            metrics = {
                "payment_history": evaluate_payment_history(applicant.payment_records),
                "overall_utilisation": calculate_overall_utilisation(cards),
                "dti": calculate_dti(applicant.monthly_income, applicant.income_type,
                                     applicant.housing_payment, applicant.loan_payments,
                                     balance, applicant.card_min_payment),
            }
            score = apply_weighting_profile(metrics, "Conservative")["score"]
            applicant.score_history.append({"month": month, "score": score})

        chart = format_score_history(applicant.score_history)
        rows = chart.splitlines()[1:]
        self.assertEqual(len(rows), 12)
        self.assertEqual(rows[0], "2025-02 | No score")
        self.assertEqual(rows[-2:], ["2025-12 | 651 | " + "#" * 35, "2026-01 | 630 | " + "#" * 33])
        self.assertEqual([r["score"] for r in applicant.score_history], [630, 651])

    def test_no_saved_scores_for_new_applicant(self):
        applicant = CreditApplicant("APP-0014", "New Applicant", 40)
        self.assertEqual(format_score_history(applicant.score_history), "No scores in this period.")
