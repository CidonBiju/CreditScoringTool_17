import io
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

from ingestion.credit_applicant import CreditApplicant, check_account_details
from ingestion.menu import run_ingestion_menu


def _make_m3_applicant(app_id: str = "APP-1001", age: int = 28) -> CreditApplicant:
    today_ym = date.today().strftime("%Y-%m")
    app = CreditApplicant(applicant_id=app_id, name="Test User", age=age)
    app.monthly_income = 3000.0
    app.card_balance = 600.0
    app.card_min_payment = 30.0
    app.accounts = [
        {
            "id": "CARD-1",
            "type": "credit_card",
            "balance": 600.0,
            "limit": 2000.0,
            "status": "open",
        }
    ]
    app.score_history = [
        {"month": today_ym, "score": 610},
        {"month": "2025-12", "score": 650},
    ]
    return app


class TestUSM109StatementBranch(unittest.TestCase):
    """US-M1-09: Statement/branch coverage and Module 3 menu integration tests."""

    def test_save_failure_and_empty_list_branches(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            buf = io.StringIO()
            with patch("builtins.input", side_effect=["2", "0"]), redirect_stdout(buf):
                run_ingestion_menu(file_path=path)
            self.assertIn("No saved applicants found.", buf.getvalue())

            inputs = [
                "1",
                "Bob Jones", "APP-2001", "40",
                "3000", "", "800", "0", "800", "0", "4000", "500", "30", "done", "done",
                "0",
            ]
            buf2 = io.StringIO()
            with (
                patch("builtins.input", side_effect=inputs),
                patch("ingestion.menu.save_applicant_record", return_value=False),
                redirect_stdout(buf2),
            ):
                run_ingestion_menu(file_path=path)
            self.assertIn("Error: could not save applicant record.", buf2.getvalue())

    def test_m3_option_5_simulate_card_payoff_preview_only(self) -> None:
        app = _make_m3_applicant()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            buf = io.StringIO()
            fake_sim = {"current_score": 610, "simulated_score": 660, "change": 50}
            with (
                patch("ingestion.menu._load_existing_applicants", return_value=[app]),
                patch("scoring.credit_scoring.simulate_card_payoff", return_value=fake_sim) as mock_sim,
                patch("builtins.input", side_effect=["5", "APP-1001", "CARD-1", "0"]),
                redirect_stdout(buf),
            ):
                run_ingestion_menu(file_path=path)
            mock_sim.assert_called_once_with(app, "CARD-1")
            self.assertIn("Not Saved", buf.getvalue())
            self.assertIn("+50", buf.getvalue())

    def test_m3_option_6_view_score_history_and_empty_fallback(self) -> None:
        app = _make_m3_applicant()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            buf = io.StringIO()
            with (
                patch("ingestion.menu._load_existing_applicants", return_value=[app]),
                patch("scoring.credit_scoring.format_score_history", return_value="CHART") as mock_hist,
                patch("builtins.input", side_effect=["6", "APP-1001", "6", "0"]),
                redirect_stdout(buf),
            ):
                run_ingestion_menu(file_path=path)
            mock_hist.assert_called_once_with(app.score_history, months=6)
            self.assertIn("CHART", buf.getvalue())

            empty_app = CreditApplicant(applicant_id="APP-1002", name="No History", age=28)
            buf_empty = io.StringIO()
            with (
                patch("ingestion.menu._load_existing_applicants", return_value=[empty_app]),
                patch("builtins.input", side_effect=["6", "APP-1002", "", "0"]),
                redirect_stdout(buf_empty),
            ):
                run_ingestion_menu(file_path=path)
            self.assertIn("No score history", buf_empty.getvalue())

    def test_m3_option_7_score_drop_alert(self) -> None:
        app = _make_m3_applicant()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            buf = io.StringIO()
            with (
                patch("ingestion.menu._load_existing_applicants", return_value=[app]),
                patch("scoring.credit_scoring.check_score_drop_alert", return_value="Dropped 40 pts"),
                patch("builtins.input", side_effect=["7", "APP-1001", "0"]),
                redirect_stdout(buf),
            ):
                run_ingestion_menu(file_path=path)
            self.assertIn("ALERT:", buf.getvalue())

    def test_m3_option_8_peer_comparison(self) -> None:
        app1 = _make_m3_applicant("APP-1001", 28)
        app2 = _make_m3_applicant("APP-1002", 30)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            buf = io.StringIO()
            cmp_res = {"age_bracket": "25-34", "bracket_average": 630.0, "difference": -20.0}
            with (
                patch("ingestion.menu._load_existing_applicants", return_value=[app1, app2]),
                patch("scoring.credit_scoring.compare_with_age_bracket", return_value=cmp_res),
                patch("builtins.input", side_effect=["8", "APP-1001", "0"]),
                redirect_stdout(buf),
            ):
                run_ingestion_menu(file_path=path)
            self.assertIn("25-34", buf.getvalue())
            self.assertIn("-20.00", buf.getvalue())

    def test_m3_option_9_recalculate_after_update_does_not_mutate_original(self) -> None:
        app = _make_m3_applicant()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            buf = io.StringIO()
            fake_res = {
                "score": 700,
                "raw_score": 700,
                "profile": "High Risk",
                "cap_flags": [],
                "score_breakdown": {},
            }
            with (
                patch("ingestion.menu._load_existing_applicants", return_value=[app]),
                patch("scoring.credit_scoring.recalculate_score", return_value=fake_res),
                patch("builtins.input", side_effect=["9", "APP-1001", "5000", "", "", "0", "", "2", "0"]),
                redirect_stdout(buf),
            ):
                run_ingestion_menu(file_path=path)
            self.assertEqual(app.monthly_income, 3000.0)
            self.assertEqual(app.card_balance, 600.0)
            self.assertIn("Not Saved to File", buf.getvalue())

    def test_m3_option_4_profile_selection_passed_to_recalculate_score(self) -> None:
        app = _make_m3_applicant()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            buf = io.StringIO()
            fake_metrics = {
                "completeness": 1.0,
                "thin_file": False,
                "dti": 0.2,
                "payment_history": {"on_time_ratio": 1.0, "late_counts": {}},
                "severe_events": 0,
            }
            fake_score = {
                "score": 710,
                "raw_score": 710,
                "profile": "High Risk",
                "score_breakdown": {},
                "cap_flags": [],
            }
            fake_affordability = {"affordable": True, "reason": "Within budget"}
            fake_suitability = {"suitable": True, "reason": "Within limit"}
            with (
                patch("ingestion.menu._load_existing_applicants", return_value=[app]),
                patch("builtins.input", side_effect=["4", "APP-1001", "5000", "24", "2", "0"]),
                patch("metrics.financial_metrics.build_metrics_profile", return_value=fake_metrics),
                patch("scoring.credit_scoring.recalculate_score", return_value=fake_score) as mock_score,
                patch("scoring.credit_scoring.flag_score_caps", return_value=[]),
                patch("decision.risk_decision.classify_risk_category", return_value="Prime"),
                patch("decision.risk_decision.validate_application", return_value=[]),
                patch("decision.risk_decision.requires_manual_review", return_value=(False, [])),
                patch("decision.risk_decision.calculate_max_loan_amount", return_value=10000.0),
                patch("decision.risk_decision.recommend_interest_rate", return_value=6.5),
                patch("decision.risk_decision.assess_repayment_affordability", return_value=fake_affordability),
                patch("decision.risk_decision.assess_loan_request_suitability", return_value=fake_suitability),
                patch("decision.risk_decision.make_lending_decision", return_value="Approve"),
                patch("decision.risk_decision.generate_decision_summary", return_value="Approved."),
                redirect_stdout(buf),
            ):
                run_ingestion_menu(file_path=path)
            mock_score.assert_called_once_with(app, "High Risk")
            self.assertIn("profile=High Risk", buf.getvalue())


class TestCreditApplicantAccountChecks(unittest.TestCase):
    """Statement and branch tests for check_account_details and CreditApplicant."""

    def test_valid_open_and_closed_accounts_with_matching_limit(self) -> None:
        today = date(2026, 12, 15)
        accounts = [
            {
                "id": "ACC-1",
                "type": "credit_card",
                "status": "open",
                "balance": 500,
                "limit": 2000,
                "opened": "2024-01-10",
                "closed": None,
            },
            {
                "id": "ACC-2",
                "type": "loan",
                "status": "closed",
                "opened": "2022-05-01",
                "closed": "2025-05-01",
            },
        ]
        check_account_details(accounts, today, credit_limit=2000)

        applicant = CreditApplicant(
            applicant_id="APP-1001",
            name="Alice Smith",
            age=30,
            accounts=accounts,
            score_history=[{"month": "2026-11", "score": 710}],
        )
        self.assertEqual(applicant.applicant_id, "APP-1001")
        self.assertEqual(len(applicant.accounts), 2)
        self.assertEqual(applicant.score_history[0]["score"], 710)

    def test_non_dict_account_raises(self) -> None:
        with self.assertRaises(ValueError):
            check_account_details(["not-a-dict"], date(2026, 12, 15))

    def test_status_and_closed_date_disagreement_raises(self) -> None:
        with self.assertRaises(ValueError):
            check_account_details(
                [{"status": "open", "closed": "2025-01-01"}],
                date(2026, 12, 15),
            )
        with self.assertRaises(ValueError):
            check_account_details(
                [{"status": "closed", "closed": None}],
                date(2026, 12, 15),
            )

    def test_future_dates_and_closed_before_opened_raise(self) -> None:
        today = date(2026, 12, 15)
        future = (today + timedelta(days=1)).isoformat()
        with self.assertRaises(ValueError):
            check_account_details(
                [{"status": "open", "opened": future, "balance": 0, "limit": 1000, "type": "credit_card"}],
                today,
            )
        with self.assertRaises(ValueError):
            check_account_details(
                [{"status": "closed", "opened": "2025-06-01", "closed": "2025-01-01"}],
                today,
            )

    def test_invalid_revolving_balance_or_limit_raises(self) -> None:
        today = date(2026, 12, 15)
        with self.assertRaises(ValueError):
            check_account_details(
                [{"status": "open", "type": "credit_card", "balance": -1, "limit": 1000}],
                today,
            )
        with self.assertRaises(ValueError):
            check_account_details(
                [{"status": "open", "type": "overdraft", "balance": 0, "limit": 0}],
                today,
            )

    def test_credit_limit_mismatch_and_invalid_type_raise(self) -> None:
        today = date(2026, 12, 15)
        accounts = [{"status": "open", "type": "store_card", "balance": 100, "limit": 1000}]
        with self.assertRaises(ValueError):
            check_account_details(accounts, today, credit_limit=500)
        with self.assertRaises(ValueError):
            check_account_details(accounts, today, credit_limit=True)

    def test_m3_options_5_to_9_error_and_fallback_branches(self) -> None:
        app = _make_m3_applicant()
        no_hist = CreditApplicant(applicant_id="APP-1002", name="No History", age=28)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            buf = io.StringIO()
            inputs = [
                # Option 5: blank card_id, then ValueError
                "5", "APP-1001", "",
                "5", "APP-1001", "BAD-CARD",
                # Option 6: invalid months fallback + ValueError
                "6", "APP-1001", "abc",
                # Option 7: no history + no alert
                "7", "APP-1002",
                "7", "APP-1001",
                # Option 8: empty list, then ValueError
                "8",
                "8", "APP-1001",
                # Option 9: invalid float fallback + ValueError
                "9", "APP-1001", "bad_income", "", "", "", "", "",
                "0",
            ]
            side_effects = [
                [app, no_hist],  # option 5 (blank card_id)
                [app, no_hist],  # option 5 (ValueError)
                [app, no_hist],  # option 6 (ValueError)
                [no_hist],  # option 7 (no history)
                [app, no_hist],  # option 7 (no alert)
                [],  # option 8 (empty list)
                [app, no_hist],  # option 8 (ValueError)
                [app, no_hist],  # option 9 (ValueError)
            ]
            with (
                patch("ingestion.menu._load_existing_applicants", side_effect=side_effects),
                patch("scoring.credit_scoring.simulate_card_payoff", side_effect=ValueError("no card")),
                patch("scoring.credit_scoring.format_score_history", side_effect=ValueError("bad hist")),
                patch("scoring.credit_scoring.check_score_drop_alert", return_value=""),
                patch("scoring.credit_scoring.compare_with_age_bracket", side_effect=ValueError("no peers")),
                patch("scoring.credit_scoring.recalculate_score", side_effect=ValueError("boom")),
                patch("builtins.input", side_effect=inputs),
                redirect_stdout(buf),
            ):
                run_ingestion_menu(file_path=path)
            out = buf.getvalue()
            self.assertIn("Card ID cannot be blank.", out)
            self.assertIn("No significant score drop alert.", out)
            self.assertIn("Recalculation failed:", out)

if __name__ == "__main__":
    unittest.main()