"""Cross-module regressions for #92–#96 and #98 using disposable applicant files."""

import io
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from gu12.test.simulation_cases import applicant, card
from ingestion.applicant_storage import (
    load_applicant_records, parse_applicant_records, save_applicant_record, serialize_applicant,
)
from ingestion.menu import run_main_menu
from metrics.financial_metrics import build_metrics_profile, monthly_debt_payments
from scoring.credit_scoring import (
    check_score_drop_alert, compare_with_age_bracket, format_score_history, simulate_card_payoff,
)


def prime():
    person = applicant(card("A", 100, 600), card("B", 0, 300), card("C", 0, 100))
    person.housing_payment = 270
    person.loan_payments = 0
    person.payment_records = ["ON_TIME"] * 5
    person.score_history = []
    return person


def run_menu_action(path, choice="0", *answers):
    """Run one action. Early validation must not turn unused answers into menu choices."""
    options = iter((choice, "0"))
    replies = iter(answers)

    def respond(prompt):
        return next(options) if prompt.startswith("Select an option") else next(replies)

    output = io.StringIO()
    with patch("builtins.input", side_effect=respond), redirect_stdout(output):
        run_main_menu(path)
    return output.getvalue()


class AssessmentWorkflow(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "applicants.txt"

    def save(self, person):
        self.assertTrue(save_applicant_record(serialize_applicant(person), self.path))

    def records(self):
        people, skipped = parse_applicant_records(load_applicant_records(self.path))
        self.assertEqual(skipped, [])
        return people

    def menu(self, *answers):
        text = run_menu_action(self.path, *answers)
        self.assertIn("Goodbye.", text)
        return text

    def assess(self, amount="", term="", profile="1"):
        # Option 4 asks for the weighting profile after the loan term.
        return self.menu("4", "app-0012", amount, term, profile)

    def test_assessment_uses_selected_weighting_profile(self):
        self.save(applicant())
        for choice, name, score in (("", "Conservative", 630), ("1", "Conservative", 630),
                                    ("2", "High Risk", 685)):
            with self.subTest(choice=choice):
                text = self.assess(profile=choice)
                self.assertIn(f"Score: {score} ", text)
                self.assertIn(f"profile={name}", text)
                self.assertNotIn("Unrecognised profile", text)

    def test_high_risk_assessment_does_not_replace_conservative_history(self):
        self.save(applicant())
        self.assertIn("Score: 630 ", self.assess())
        self.assertEqual(self.records()[0].score_history[0]["score"], 630)
        before = self.path.read_bytes()
        self.assertIn("Score: 685 ", self.assess(profile="2"))
        self.assertEqual(self.path.read_bytes(), before)

    def test_card_balance_preview_matches_payoff_without_writing(self):
        self.save(applicant())
        before = self.path.read_bytes()
        payoff = self.menu("5", "APP-0012", "C1")
        preview = self.menu("9", "APP-0012", "", "", "", "0", "", "1")
        self.assertIn("Simulated score: 714", payoff)
        self.assertIn("Final score: 714", preview)
        self.assertEqual(self.path.read_bytes(), before)

    def test_preview_does_not_guess_how_to_split_a_new_card_total(self):
        self.save(prime())
        before = self.path.read_bytes()
        preview = self.menu("9", "APP-0012", "", "", "", "75", "", "1")
        self.assertIn("multiple open cards", preview)
        self.assertNotIn("Final score:", preview)
        self.assertEqual(self.path.read_bytes(), before)

    def test_menu_history_alert_and_comparison_read_the_saved_assessment(self):
        person = prime()
        today = date.today()
        previous = date(today.year - (today.month == 1), today.month - 1 or 12, 1)
        person.score_history = [{"month": previous.strftime("%Y-%m"), "score": 840}]
        self.save(person)
        self.assertIn("Score: 817 ", self.assess())
        before = self.path.read_bytes()
        self.assertIn(" | 817 |", self.menu("6", "APP-0012", "2"))
        self.assertIn("dropped by 23 points", self.menu("7", "APP-0012"))
        self.assertIn("Bracket average: 817.00", self.menu("8", "APP-0012"))
        self.assertEqual(self.path.read_bytes(), before)

    def test_invalid_loan_inputs_return_to_menu_without_a_decision_or_write(self):
        self.save(prime())
        original = self.path.read_bytes()
        for amount, term in (("0", "24"), ("-1", "24"), ("nan", "24"), ("inf", "24"),
                             ("abc", "24"), ("0.001", "24"), ("9.99e25", "1"),
                             ("1__0", "24"), ("5000", "1_2"), ("5000", "0"), ("5000", "-2"),
                             ("5000", "abc"), ("5000", "2.5")):
            with self.subTest(amount=amount, term=term):
                text = self.assess(amount, term)
                self.assertIn("Loan request validation errors", text)
                self.assertNotIn("Decision:", text)
                self.assertEqual(self.path.read_bytes(), original)

    def test_only_blank_inputs_use_defaults(self):
        self.save(prime())
        text = self.assess()
        for part in ("Decision: APPROVE", "Amount: GBP 5,000.00", "Term (months): 24",
                     "Monthly repayment: GBP 219.36"):
            self.assertIn(part, text)

    def test_interest_changes_a_borderline_decision(self):
        self.save(prime())
        # Principal alone gives £875. At 5.5% the payment is £926.01.
        self.assertIn("Decision: REJECT", self.assess("21000", "24"))

    def test_affordability_at_40_percent_is_independent_of_payment_split(self):
        # Both splits plus the £30 card minimum leave £870.96 to reach 40% of £3,000.
        # Over 24 months at 5.5%, these requests cost £870.95, £870.96 and £870.97.
        requests = (("19751.27", "APPROVE"), ("19751.50", "REJECT"), ("19751.72", "REJECT"))
        for housing, loans in ((251.01, 48.03), (251.00, 48.04)):
            person = prime()
            person.housing_payment = housing
            person.loan_payments = loans
            self.save(person)
            for amount, expected in requests:
                with self.subTest(housing=housing, loans=loans, amount=amount):
                    self.assertIn(f"Decision: {expected}", self.assess(amount, "24"))

    def test_estimated_card_minimum_keeps_decimal_precision(self):
        self.assertEqual(monthly_debt_payments(0, 0, 11, 0), 0.33)
        # The existing 3% estimate can include fractions of a penny.
        self.assertEqual(monthly_debt_payments(0, 0, 11.11, 0), 0.3333)

    def test_card_fallback_and_ceiling_match_metrics(self):
        person = prime()
        person.housing_payment = 300
        person.accounts[0]["balance"] = person.card_balance = 600
        person.accounts[0]["limit"] = 5600
        person.card_min_payment = 0
        self.save(person)
        self.assertEqual(build_metrics_profile(person, date.today())["dti"], 10.6)
        # £886.32 plus £300 housing and £18 estimated minimum crosses 40%.
        self.assertIn("Decision: REJECT", self.assess("20100", "24"))
        person.housing_payment = 270
        person.accounts[0]["balance"] = person.card_balance = 50
        person.card_min_payment = 90
        self.save(person)
        # Cap £90 at £50, leaving room for a monthly payment of £864.27.
        self.assertIn("Decision: APPROVE", self.assess("19600", "24"))

    def test_latest_saved_revision_is_used_once_everywhere(self):
        person = applicant()
        self.save(person)
        other = prime()
        other.applicant_id = "APP-1010"
        self.save(other)
        person.applicant_id = " app-0012 "
        person.monthly_income = 6000
        self.save(person)
        self.assertEqual(len(load_applicant_records(self.path)), 3)
        self.assertEqual([p.monthly_income for p in self.records()], [6000, 3000])
        self.assertEqual(self.menu("2").count("APP-0012 |"), 1)
        self.assertIn("income=£6000.00", self.menu("3", "app-0012"))
        self.assertIn("Score: 688 ", self.assess())
        self.assertEqual(self.records()[1].score_history, [])

    def test_invalid_last_row_does_not_hide_a_valid_revision(self):
        self.save(prime())
        self.assertTrue(save_applicant_record("{", self.path))
        self.assertIn("Score: 817 ", self.assess())
        self.assertIn("Warning:", self.menu("2"))

    def test_mismatched_cards_block_both_entry_and_existing_records(self):
        text = self.menu("1", "Example Person", "APP-0012", "35", "3000", "salaried",
                         "270", "0", "450", "600", "1000", "400", "30",
                         "Card A", "credit_card", "600", "400", "2020-01-01", "none", "open",
                         "Card B", "credit_card", "400", "200", "2020-01-01", "none", "open",
                         "done", "ON_TIME", "done")
        self.assertIn("total card balance", text.lower())
        self.assertFalse(self.path.exists())
        person = applicant(card("A", 400, 600), card("B", 200, 400))
        person.card_balance = 400
        self.save(person)
        before = self.path.read_bytes()
        text = self.assess()
        self.assertIn("total card balance", text.lower())
        self.assertNotIn("Decision:", text)
        self.assertEqual(self.path.read_bytes(), before)

    def test_exclude_other_accounts_and_closed_cards_from_total(self):
        person = applicant(card("A", 0.10, 600), card("B", 0.20, 400), minimum=0)
        person.accounts.extend([dict(card("C", 300, 400), status="closed", closed="2025-01-01"),
                                dict(card("D", 100, 500), type="loan")])
        self.save(person)
        self.assertIn("Decision:", self.assess())

    def test_repeat_assessment_updates_one_month_and_preserves_prior_months(self):
        person = prime()
        now = date.today()
        previous = date(now.year - (now.month == 1), now.month - 1 or 12, 1)
        old = {"month": previous.strftime("%Y-%m"), "score": 840}
        person.score_history = [old]
        self.save(person)
        self.assertIn("Score: 817 ", self.assess())
        first = self.path.read_bytes()
        self.assess()
        self.assertEqual(first, self.path.read_bytes())
        current = self.records()[0]
        self.assertEqual(current.score_history, [{"month": now.strftime("%Y-%m"), "score": 817}, old])
        self.assertIn("dropped by 23 points", check_score_drop_alert(current.score_history))
        self.assertIn(" | 817 |", format_score_history(current.score_history))
        simulate_card_payoff(current, "A")
        self.assertEqual(self.path.read_bytes(), first)
        current.payment_records[-1] = "MISSED"
        self.save(current)
        self.assertIn("Score: 599 (raw=773", self.assess())
        people = self.records()
        self.assertEqual(people[0].score_history, [{"month": now.strftime("%Y-%m"), "score": 599}, old])
        self.assertEqual(compare_with_age_bracket(599, 35, people)["bracket_average"], 599)

    def test_new_month_rolls_over_and_failed_scoring_never_writes(self):
        person = prime()
        self.save(person)
        with patch("ingestion.menu.date") as clock, patch("scoring.credit_scoring.date", clock):
            for today in (date(2026, 12, 31), date(2027, 1, 1)):
                clock.today.return_value = today
                self.assess()
        self.assertEqual([entry["month"] for entry in self.records()[0].score_history],
                         ["2027-01", "2026-12"])
        person.payment_records = []
        self.save(person)
        original = self.path.read_bytes()
        self.assertIn("Scoring failed", self.assess())
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(len(self.records()[0].score_history), 2)

    def test_history_save_failure_is_visible(self):
        self.save(prime())
        original = self.path.read_bytes()
        with patch("ingestion.menu.save_applicant_record", return_value=False):
            self.assertIn("could not save score history", self.assess().lower())
        self.assertEqual(self.path.read_bytes(), original)

    def test_save_incomplete_record_with_warning_but_prevent_assessment(self):
        text = self.menu("1", "Example Person", "APP-0012", "35", "3000", "salaried",
                         "270", "0", "450", "100", "1000", "100", "30",
                         "done", "ON_TIME", "done")
        self.assertIn("Warning: missing card details", text)
        self.assertEqual(self.records()[0].card_balance, 100)
        original = self.path.read_bytes()
        result = self.assess()
        self.assertIn("Financial validation failed", result)
        self.assertNotIn("Decision:", result)
        self.assertEqual(self.path.read_bytes(), original)

    def test_first_assessment_preserves_imported_row_without_newline(self):
        row = serialize_applicant(prime())
        self.path.write_text(row, encoding="utf-8")
        self.assess()
        self.assertEqual(load_applicant_records(self.path)[0], row)
        history = self.records()[0].score_history
        self.assertTrue(history, "Assessment did not save a monthly score")
        self.assertEqual(history[0]["score"], 817)

    def test_malformed_history_is_reported_and_left_untouched(self):
        person = prime()
        person.score_history = [{"month": "2025-13", "score": 750}]
        self.save(person)
        original = self.path.read_bytes()
        self.assertIn("could not save score history", self.assess())
        self.assertEqual(self.path.read_bytes(), original)

    def test_repayment_at_zero_interest_and_penny_rounding(self):
        from decision.risk_decision import calculate_monthly_repayment

        self.assertEqual(calculate_monthly_repayment(1200, 0, 12), 100)
        self.assertEqual(calculate_monthly_repayment(10.01, 0, 2), 5.01)
        self.assertEqual(calculate_monthly_repayment(21000, 5.5, 24), 926.01)
