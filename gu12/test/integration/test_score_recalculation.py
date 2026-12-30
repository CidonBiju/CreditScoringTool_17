"""#18 integration with saved records, summaries, cap reasons and the runnable demo."""

import subprocess
import sys
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from decision.risk_decision import classify_risk_category
from gu12.test.recalculation_cases import applicant
from ingestion.applicant_storage import (
    load_applicant_records, parse_applicant_records, save_applicant_record, serialize_applicant,
)
from metrics.financial_metrics import build_metrics_profile
from scoring.credit_scoring import generate_score_summary, rank_score_factors, recalculate_score


class RecalculationIntegration(unittest.TestCase):
    def test_reload_each_revision_without_writing_history(self):
        person = applicant()
        with TemporaryDirectory() as directory:
            for income, expected in ((3000, 630), (6000, 688)):
                person.monthly_income = income
                path = Path(directory) / f"revision-{income}.txt"
                self.assertTrue(save_applicant_record(serialize_applicant(person), path))
                original = path.read_bytes()
                people, skipped = parse_applicant_records(load_applicant_records(path))
                self.assertEqual(skipped, [])
                result = recalculate_score(people[0])
                self.assertEqual(result["score"], expected)
                self.assertEqual(people[0].score_history, [{"month": "2025-12", "score": 501}])
                self.assertEqual(path.read_bytes(), original)
        ranked = rank_score_factors(result["score_breakdown"])
        self.assertEqual(ranked["top_positive"], [("payment_history", 88), ("dti", 38.5)])
        self.assertIn("Your credit score is 688.", generate_score_summary(result["score"], ranked))

    def test_both_reasons_survive_one_cap_and_clear_after_correction(self):
        person = applicant(last_payment="MISSED")
        person.public_records = [{"type": "BANKRUPTCY", "date": date.today().isoformat()}]
        result = recalculate_score(person, "High Risk")
        self.assertEqual((result["raw_score"], result["score"]), (652, 599))
        self.assertEqual(len(result["cap_flags"]), 2)
        self.assertIn("payment", result["cap_flags"][0])
        self.assertIn("severity 4", result["cap_flags"][1])
        self.assertEqual(classify_risk_category(result["score"], build_metrics_profile(person, date.today())),
                         "High Risk")
        person.payment_records[-1] = "LATE_30"
        person.public_records.clear()
        updated = recalculate_score(person, "High Risk")
        self.assertEqual((updated["score"], updated["cap_flags"]), (685, []))

    def test_real_partial_profile_rejects_missing_scoring_inputs(self):
        person = applicant()
        person.searches = [{"kind": "hard", "date": "invalid"}]
        self.assertEqual(recalculate_score(person)["score"], 630)
        for field, value, reason in (("payment_records", [], "payment"), ("monthly_income", 0, "debt"),
                                     ("accounts", [], "utilisation")):
            changed = applicant()
            setattr(changed, field, value)
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                recalculate_score(changed)

    def test_officer_demo_runs_from_project_root(self):
        root = Path(__file__).resolve().parents[3]
        run = subprocess.run([sys.executable, "-B", "-m", "gu12.demo_score_recalculation"],
                             cwd=root, capture_output=True, text=True, check=True, timeout=15)
        self.assertEqual([line for line in run.stdout.splitlines() if " | Raw" in line], [
            "Conservative | Raw 630 | Final 630",
            "Conservative | Raw 688 | Final 688",
            "Conservative | Raw 666 | Final 599",
        ])
        self.assertIn("missed or defaulted payment", run.stdout)

    def test_recalculation_requires_a_parsed_applicant_and_known_profile(self):
        row = serialize_applicant(applicant())
        with self.assertRaisesRegex(ValueError, "CreditApplicant"):
            recalculate_score(row)
        people, skipped = parse_applicant_records([row])
        self.assertEqual(skipped, [])
        with self.assertRaisesRegex(ValueError, "profile"):
            recalculate_score(people[0], "Balanced")
        self.assertEqual(recalculate_score(people[0])["score"], 630)
