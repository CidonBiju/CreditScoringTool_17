"""#17 integration with storage, metrics, weighting and risk classification."""

import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from decision.risk_decision import classify_risk_category, requires_manual_review
from gu12.test.score_cap_cases import PAYMENT, RECORD
from ingestion.applicant_storage import (
    load_applicant_records, parse_applicant_records, save_applicant_record, serialize_applicant,
)
from ingestion.credit_applicant import CreditApplicant
from metrics.financial_metrics import build_metrics_profile
from scoring.credit_scoring import SEVERE_SCORE_CAP, apply_weighting_profile, flag_score_caps


class CapIntegration(unittest.TestCase):
    def test_reload_and_explain_a_high_raw_score(self):
        applicant = CreditApplicant(
            "APP-0017", "Example Person", 35, monthly_income=3000, housing_payment=270,
            card_balance=100, card_min_payment=30, payment_records=["ON_TIME"] * 5,
            accounts=[{"id": "C1", "type": "credit_card", "status": "open", "opened": "2020-01-01",
                       "limit": 1000, "balance": 100}],
            public_records=[{"type": "BANKRUPTCY", "date": "2025-01-01", "discharged": False}],
        )
        with TemporaryDirectory() as folder:
            path = Path(folder) / "applicants.txt"
            self.assertTrue(save_applicant_record(serialize_applicant(applicant), path))
            people, skipped = parse_applicant_records(load_applicant_records(path))
        self.assertEqual(skipped, [])
        metrics = build_metrics_profile(people[0], date(2026, 12, 30))
        self.assertEqual(metrics["completeness"], "COMPLETE")
        raw = apply_weighting_profile(metrics, "Conservative")["score"]
        self.assertEqual(raw, 817)
        self.assertEqual(classify_risk_category(raw, metrics), "Prime")
        reasons = flag_score_caps(metrics, raw)
        self.assertEqual(reasons, [RECORD.format(4)])
        # The caller uses the numeric limit directly, never parses the officer message.
        final = SEVERE_SCORE_CAP if reasons else raw
        self.assertEqual(final, 599)
        self.assertEqual(flag_score_caps(metrics, final), [])
        risk = classify_risk_category(final, metrics)
        self.assertEqual(risk, "High Risk")
        request = {"amount": 2000, "term_months": 24, "purpose": "Example"}
        review, messages = requires_manual_review(final, risk, metrics, request)
        self.assertTrue(review)
        self.assertIn("Applicant is classified as High Risk.", messages)

    def test_payment_codes_and_six_year_record_expiry(self):
        person = CreditApplicant("APP-0018", "Example Person", 45,
                                 public_records=[{"type": "IVA", "date": "2020-12-30"}])
        for code, expected in (("MISSED", [PAYMENT]), ("DEFAULT", [PAYMENT]), ("LATE_90", [])):
            person.payment_records = [code]
            with self.subTest(code=code):
                active = build_metrics_profile(person, date(2026, 12, 29))
                expired = build_metrics_profile(person, date(2026, 12, 30))
                self.assertEqual(flag_score_caps(active, 710), expected + [RECORD.format(3)])
                self.assertEqual(flag_score_caps(expired, 710), expected)

    def test_missing_payment_data_from_profile_builder(self):
        person = CreditApplicant("APP-0019", "New Applicant", 26)
        metrics = build_metrics_profile(person, date(2026, 12, 30))
        with self.assertRaisesRegex(ValueError, "payment_history"):
            flag_score_caps(metrics, 720)

    def test_future_record_is_unknown_rather_than_clear(self):
        person = CreditApplicant("APP-0020", "Example Person", 42, payment_records=["DEFAULT"],
                                 public_records=[{"type": "IVA", "date": "2026-12-31"}])
        metrics = build_metrics_profile(person, date(2026, 12, 30))
        self.assertIsNone(metrics["negative_records"])
        with self.assertRaisesRegex(ValueError, "negative_records"):
            flag_score_caps(metrics, 710)
