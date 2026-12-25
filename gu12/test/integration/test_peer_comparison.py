"""#16 integration with ingestion, metrics, weighting, history and alerts."""

import unittest
from datetime import date
from unittest.mock import patch

from ingestion.applicant_input import validate_personal_info
from ingestion.credit_applicant import CreditApplicant
from metrics.financial_metrics import (
    calculate_dti, calculate_overall_utilisation, evaluate_payment_history,
)
from scoring.credit_scoring import (
    apply_weighting_profile, check_score_drop_alert, compare_with_age_bracket, format_score_history,
)


class ApplicantComparison(unittest.TestCase):
    @patch("scoring.credit_scoring.date")
    def test_same_profile_latest_scores_chart_and_alert(self, clock):
        clock.today.return_value = date(2026, 1, 15)
        people = []
        for identifier, age, balance in (("APP-0016", 25, 600), ("APP-0017", 34, 455),
                                         ("APP-0018", 35, 450)):
            self.assertEqual(validate_personal_info("Example Person", identifier, age), [])
            applicant = CreditApplicant(identifier, "Example Person", age, monthly_income=3000,
                                        housing_payment=1200, loan_payments=570, card_min_payment=30,
                                        card_balance=balance, payment_records=["ON_TIME"] * 4 + ["LATE_30"],
                                        accounts=[{"id": "C1", "type": "credit_card", "status": "open",
                                                   "limit": 1000, "balance": balance}])
            metrics = {
                "payment_history": evaluate_payment_history(applicant.payment_records),
                "dti": calculate_dti(applicant.monthly_income, applicant.income_type,
                                     applicant.housing_payment, applicant.loan_payments,
                                     applicant.card_balance, applicant.card_min_payment),
                "overall_utilisation": calculate_overall_utilisation(applicant.accounts),
            }
            current = apply_weighting_profile(metrics, "Conservative")["score"]
            applicant.score_history.append({"month": "2026-01", "score": current})
            people.append(applicant)

        scores = [person.score_history[0]["score"] for person in people]
        self.assertEqual(scores, [630, 650, 651])
        history = people[0].score_history
        history.append({"month": "2025-12", "score": 651})
        self.assertEqual(compare_with_age_bracket(scores[0], people[0].age, people),
                         {"age_bracket": "25-34", "bracket_average": 640.0, "difference": -10.0})
        self.assertIn("2026-01 | 630", format_score_history(history, 2))
        self.assertIn("dropped by 21 points", check_score_drop_alert(history))

    def test_new_applicant_without_history(self):
        person = CreditApplicant("APP-0019", "Example Person", 18)
        self.assertEqual(validate_personal_info(person.name, person.applicant_id, person.age), [])
        self.assertEqual(check_score_drop_alert(person.score_history), "")
        with self.assertRaisesRegex(ValueError, "No scores"):
            compare_with_age_bracket(600, person.age, [person])
