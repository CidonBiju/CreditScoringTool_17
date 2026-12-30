"""#18 control flow through request checks, fresh metrics and the cap branch."""

import unittest
from datetime import date
from unittest.mock import patch

from gu12.test.recalculation_cases import applicant
from metrics.financial_metrics import build_metrics_profile
from scoring.credit_scoring import recalculate_score


class RecalculationFlow(unittest.TestCase):
    @patch("scoring.credit_scoring.build_metrics_profile")
    def test_invalid_request_stops_before_metric_build(self, build):
        for person, profile, reason in ((None, "", "CreditApplicant"), (applicant(), "", "profile")):
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                recalculate_score(person, profile)
        build.assert_not_called()

    @patch("scoring.credit_scoring.apply_weighting_profile")
    def test_failed_build_or_missing_input_stops_before_weighting(self, weight):
        for field, value, reason in (
            ("accounts", [None], "Malformed"), ("monthly_income", 0, "debt-to-income"),
            ("payment_records", [], "payment"), ("payment_records", ["NO_PAYMENT_DUE"], "payment"),
            ("accounts", [], "utilisation"),
        ):
            person = applicant()
            setattr(person, field, value)
            with self.subTest(reason=reason, value=value), self.assertRaisesRegex(ValueError, reason):
                recalculate_score(person)
        weight.assert_not_called()

    @patch("scoring.credit_scoring.date")
    @patch("scoring.credit_scoring.build_metrics_profile", wraps=build_metrics_profile)
    def test_rebuild_each_time_even_across_record_expiry(self, build, clock):
        person = applicant()
        person.public_records = [{"type": "IVA", "date": "2020-12-30"}]
        clock.today.side_effect = [date(2026, 12, 29), date(2026, 12, 30)]
        self.assertEqual(recalculate_score(person)["score"], 599)
        self.assertEqual(recalculate_score(person, "Conservative")["score"], 630)
        self.assertEqual(build.call_count, 2)
