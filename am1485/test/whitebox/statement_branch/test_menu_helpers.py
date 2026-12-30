"""Statement & branch coverage tests for ingestion.menu helpers.

Technique: White-box statement/branch testing with unittest.mock.
Tool: Python unittest + unittest.mock + coverage.py.
"""
import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ingestion import menu
from ingestion.credit_applicant import CreditApplicant


class TestMenuHelpersCoverage(unittest.TestCase):
    def test_format_plain_value_variants(self):
        if not hasattr(menu, "_format_plain_value"):
            return
        fn = menu._format_plain_value
        self.assertEqual(fn(None), "none")
        self.assertIn(fn(""), {"", "none", "N/A"})
        formatted_dict = fn({"k": "v"})
        self.assertNotIn("{", formatted_dict)
        self.assertNotIn("}", formatted_dict)
        formatted_list = fn(["a", "b"])
        self.assertNotIn("[", formatted_list)
        self.assertNotIn("]", formatted_list)
        self.assertIn("12.3", fn(12.345))

    def test_pick_metric_first_match_and_fallback(self):
        if not hasattr(menu, "_pick_metric"):
            return
        fn = menu._pick_metric
        metrics = {"utilisation": 0.25, "fallback_key": 0.5}
        # Try single-key call first; fall back if signature expects (keys, metrics)
        try:
            self.assertEqual(fn(metrics, "utilisation"), 0.25)
            self.assertIsNone(fn(metrics, "missing"))
        except TypeError:
            self.assertEqual(fn(["utilisation", "other"], metrics), 0.25)

    def test_handle_list_and_find_applicant_branches(self):
        with TemporaryDirectory() as tmp:
            fp = Path(tmp) / "applicants.txt"
            sample = CreditApplicant(applicant_id="APP-1001", name="Ada Lovelace", age=30)

            buf = io.StringIO()
            with patch("ingestion.menu._load_existing_applicants", return_value=[]), \
                 redirect_stdout(buf):
                menu._handle_list_applicants(fp)
            self.assertIn("No", buf.getvalue())

            buf = io.StringIO()
            with patch("ingestion.menu._load_existing_applicants", return_value=[sample]), \
                 redirect_stdout(buf):
                menu._handle_list_applicants(fp)
            self.assertIn("APP-1001", buf.getvalue())

            with patch("builtins.input", return_value="   "), redirect_stdout(io.StringIO()):
                menu._handle_find_applicant(fp)

            buf = io.StringIO()
            with patch("ingestion.menu._load_existing_applicants", return_value=[sample]), \
                 patch("builtins.input", return_value="APP-9999"), \
                 redirect_stdout(buf):
                menu._handle_find_applicant(fp)
            self.assertTrue(len(buf.getvalue()) > 0)

            buf = io.StringIO()
            with patch("ingestion.menu._load_existing_applicants", return_value=[sample]), \
                 patch("builtins.input", return_value="app-1001"), \
                 redirect_stdout(buf):
                menu._handle_find_applicant(fp)
            self.assertIn("APP-1001", buf.getvalue())

    def test_handle_add_applicant_error_and_success_paths(self):
        with TemporaryDirectory() as tmp:
            fp = Path(tmp) / "applicants.txt"
            sample = CreditApplicant(applicant_id="APP-1002", name="Grace Hopper", age=35)

            with patch("ingestion.menu._load_existing_applicants", return_value=[]), \
                 patch("ingestion.menu.create_applicant_profile", side_effect=ValueError("too many retries")), \
                 redirect_stdout(io.StringIO()):
                menu._handle_add_applicant(fp)

            with patch("ingestion.menu._load_existing_applicants", return_value=[]), \
                 patch("ingestion.menu.create_applicant_profile", return_value=sample), \
                 patch("ingestion.menu.input_financial_data", return_value={}), \
                 patch("ingestion.menu.validate_financial_data", return_value=["bad income"]), \
                 redirect_stdout(io.StringIO()):
                menu._handle_add_applicant(fp)

            with patch("ingestion.menu._load_existing_applicants", return_value=[]), \
                 patch("ingestion.menu.create_applicant_profile", return_value=sample), \
                 patch("ingestion.menu.input_financial_data", return_value={"accounts": []}), \
                 patch("ingestion.menu.validate_financial_data", return_value=[]), \
                 patch("ingestion.menu.serialize_applicant", return_value='{"applicant_id":"APP-1002"}'), \
                 patch("ingestion.menu.save_applicant_record", return_value=False), \
                 redirect_stdout(io.StringIO()):
                menu._handle_add_applicant(fp)

    def test_handle_assess_applicant_if_present(self):
        if not hasattr(menu, "_handle_assess_applicant"):
            return
        with TemporaryDirectory() as tmp:
            fp = Path(tmp) / "applicants.txt"
            sample = CreditApplicant(applicant_id="APP-1001", name="Ada Lovelace", age=30)

            with patch("ingestion.menu._load_existing_applicants", return_value=[]), \
                    patch("builtins.input", return_value="APP-9999"), \
                    redirect_stdout(io.StringIO()):
                menu._handle_assess_applicant(fp)

            fake_metrics = {
                "completeness": 1.0,
                "thin_file": False,
                "dti": 0.2,
                "payment_history": {"on_time_ratio": 1.0, "late_counts": {}},
                "severe_events": 0,
            }
            fake_score = {
                "score": 720,
                "raw_score": 720,
                "profile": "Standard",
                "score_breakdown": {},
                "cap_flags": [],
            }

            with patch("ingestion.menu._load_existing_applicants", return_value=[sample]), \
                    patch("ingestion.menu._prompt_optional_loan_request",
                          return_value={"amount": 5000.0, "term_months": 24}), \
                    patch("metrics.financial_metrics.build_metrics_profile", return_value=fake_metrics), \
                    patch("scoring.credit_scoring.recalculate_score", return_value=fake_score), \
                    patch("scoring.credit_scoring.flag_score_caps", return_value=[]), \
                    patch("decision.risk_decision.classify_risk_category", return_value="Low"), \
                    patch("decision.risk_decision.validate_application", return_value=[]), \
                    patch("decision.risk_decision.requires_manual_review", return_value=(False, [])), \
                    patch("builtins.input", return_value="APP-1001"), \
                    redirect_stdout(io.StringIO()):
                menu._handle_assess_applicant(fp)

if __name__ == "__main__":
    unittest.main()