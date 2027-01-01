"""Issue #100. Exercise input, persistence, metrics, scoring and lending together."""

import io
import json
import unittest
from contextlib import redirect_stdout
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from gu12.test.integration.test_assessment_workflow import prime, run_menu_action
from ingestion.applicant_storage import (
    load_applicant_records, parse_applicant_records, save_applicant_record, serialize_applicant,
)
from ingestion.menu import run_main_menu
from metrics.financial_metrics import build_metrics_profile, calculate_dti
from scoring.credit_scoring import recalculate_score


def finances(expenses="450", balance="100", limit="1000", status="open", closed="none",
             opened="2020-01-01", payments=("ON_TIME",), include_card=True):
    fields = ["3000", "salaried", "270", "0", expenses, balance, "1000", balance, "30"]
    if include_card:
        fields += ["First Card", "credit_card", limit, balance, opened, closed, status]
    return fields + ["done", *payments, "done"]


class AssessmentQuality(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "applicants.txt"

    def menu(self, *answers):
        text = run_menu_action(self.path, *answers)
        self.assertIn("Goodbye.", text)
        return text

    def add(self, **kwargs):
        return self.menu("1", "Example Person", "APP-0012", "35", *finances(**kwargs))

    def save(self, person):
        self.assertTrue(save_applicant_record(serialize_applicant(person), self.path))

    def latest(self):
        people, errors = parse_applicant_records(load_applicant_records(self.path))
        self.assertEqual(errors, [])
        self.assertEqual(len(people), 1)
        return people[0]

    def assess(self):
        return self.menu("4", "APP-0012", "5000", "24", "1")

    def update_option(self):
        # A payoff simulation or a score preview cannot save an applicant edit.
        for line in self.menu().splitlines():
            number, _, label = line.partition(". ")
            if number.isdigit() and label.startswith("Update financial details"):
                return number
        self.fail("Missing menu option to update and save financial details and accounts")

    def test_same_exact_dti_gets_same_risk_and_decision(self):
        for income, housing, loan in ((2000, 900, 269.90), (3000, 1400, 369.85)):
            with self.subTest(income=income):
                person = prime()
                person.monthly_income = income
                person.housing_payment = housing
                person.loan_payments = loan
                self.save(person)
                text = self.assess()
                for expected in ("DTI: 60.00", "Risk category: High Risk", "Decision: REFER"):
                    self.assertIn(expected, text)

    def test_dti_rounds_once_after_income_adjustment(self):
        for kind, income in (("salaried", 3000), ("contract", 3000), ("self_employed", 4000)):
            adjusted = {"salaried": 3000, "contract": 2700, "self_employed": 3400}[kind]
            for ratio, expected in ((39995, 40), (59995, 60), (60005, 60)):
                with self.subTest(kind=kind, ratio=ratio):
                    payment = adjusted * ratio / 100000
                    self.assertEqual(calculate_dti(income, kind, payment, 0, 0, 0), expected)

    def test_open_revolving_debt_cannot_disappear_beside_valid_cards(self):
        for kind in ("credit_card", "store_card", "overdraft"):
            with self.subTest(kind=kind):
                person = prime()
                person.accounts[0].update(type=kind, balance=750, limit=0)
                person.card_balance = 750 if kind == "credit_card" else 0
                self.save(person)
                before = self.path.read_bytes()
                text = self.assess()
                self.assertIn("limit", text.lower())
                self.assertNotIn("Decision:", text)
                self.assertEqual(before, self.path.read_bytes())
                with self.assertRaises(ValueError):
                    recalculate_score(person)

    def test_reject_invalid_accounts_before_saving(self):
        future = (date.today() + timedelta(days=1)).isoformat()
        for changes in (dict(limit="0"), dict(limit="900"), dict(closed="2024-01-01"),
                        dict(status="closed", balance="0"), dict(opened=future),
                        dict(status="closed", closed=future, balance="0")):
            with self.subTest(changes=changes):
                self.assertIn("Financial validation failed", self.add(**changes))
                self.assertFalse(self.path.exists())

    def test_legacy_open_card_with_closing_date_cannot_be_assessed(self):
        person = prime()
        person.accounts[0]["closed"] = "2024-01-01"
        self.save(person)
        text = self.assess()
        self.assertNotIn("Decision:", text)
        self.assertIn("closed", text.lower())
        self.assertEqual(self.latest().score_history, [])

    def test_non_debt_expenses_must_leave_positive_surplus(self):
        # £3,000 income minus £300 commitments and £219.36 new repayment.
        for expenses, decision in ((2480.63, "APPROVE"), (2480.64, "REJECT"), (2950, "REJECT")):
            with self.subTest(expenses=expenses):
                person = prime()
                person.monthly_expenses = expenses
                self.save(person)
                text = self.assess()
                self.assertIn("Decision: " + decision, text)
                self.assertIn("DTI: 10.00", text)
                self.assertIn("Score: 817 ", text)
                if decision == "REJECT":
                    self.assertIn("expenses", text.lower())
                self.assertEqual(self.latest().monthly_expenses, expenses)

    def test_missing_legacy_expenses_never_imply_free_living_costs(self):
        data = json.loads(serialize_applicant(prime()))
        data.pop("monthly_expenses", None)
        self.assertTrue(save_applicant_record(json.dumps(data), self.path))
        before = self.path.read_bytes()
        text = self.assess()
        self.assertIn("expenses", text.lower())
        self.assertNotIn("Decision: APPROVE", text)
        self.assertEqual(self.path.read_bytes(), before)

    def test_complete_missing_cards_under_original_id(self):
        self.assertIn("Warning: missing card details", self.add(include_card=False))
        self.assertIn("Updated applicant APP-0012", self.menu(
            self.update_option(), " app-0012 ", *finances(expenses="605.20"), "yes"))
        self.assertEqual(len(load_applicant_records(self.path)), 2)
        self.assertIn("605.20", self.menu("3", "APP-0012"))
        self.assertIn("Decision:", self.assess())
        self.assertEqual(self.latest().monthly_expenses, 605.2)
        self.assertEqual(len(self.latest().score_history), 1)

    def test_edit_preserves_identity_history_and_unrelated_data(self):
        person = prime()
        person.score_history = [{"month": "2025-03", "score": 640}]
        person.public_records = [{"type": "CCJ", "date": "2024-01-01", "satisfied": True}]
        person.searches = [{"date": "2025-05-01", "kind": "soft"}]
        self.save(person)
        self.menu(self.update_option(), "APP-0012", *finances(payments=()), "yes")
        result = self.latest()
        self.assertEqual(len(result.accounts), 1)
        for field in ("name", "age", "applicant_id", "public_records", "searches",
                      "payment_records", "score_history"):
            self.assertEqual(getattr(result, field), getattr(person, field))

    def test_cancelled_invalid_and_unknown_edits_leave_file_intact(self):
        self.save(prime())
        before = self.path.read_bytes()
        update = self.update_option()
        self.assertIn("not found", self.menu(update, "APP-9999"))
        self.assertIn("cancel", self.menu(update, "APP-0012", *finances(), "no").lower())
        self.assertIn("Financial validation failed", self.menu(update, "APP-0012", *finances(limit="0")))
        self.assertEqual(before, self.path.read_bytes())

    def test_no_payments_due_does_not_imply_complete_history(self):
        person = prime()
        person.payment_records = ["NO_PAYMENT_DUE"] * 6
        self.save(person)
        self.assertIn("Completeness: PARTIAL", self.assess())
        self.assertFalse(self.latest().score_history)
        person.payment_records.append("ON_TIME")
        self.assertEqual(build_metrics_profile(person, date.today())["completeness"], "COMPLETE")

    def test_non_revolving_accounts_alone_cannot_supply_utilisation(self):
        person = prime()
        person.accounts[0]["type"] = "loan"
        person.accounts = person.accounts[:1]
        person.card_balance = 0
        profile = build_metrics_profile(person, date.today())
        self.assertEqual(profile["completeness"], "PARTIAL")
        self.assertTrue(any("utilisation" in message for message in profile["data_issues"]))

    def test_one_penny_over_limit_is_reported_even_when_display_rounds_to_100(self):
        person = prime()
        person.accounts[0].update(balance=200.01, limit=200)
        person.card_balance = 200.01
        profile = build_metrics_profile(person, date.today())
        self.assertEqual(profile["card_utilisation"]["highest_pct"], 100.0)
        self.assertEqual(profile["card_utilisation"]["over_limit"], 1)
        self.assertEqual(profile["overall_utilisation"]["over_limit_accounts"], 1)
        self.save(person)
        self.assertIn("Decision: REFER", self.assess())

    def test_card_percentages_agree_for_halfway_values(self):
        person = prime()
        person.accounts = person.accounts[:1]
        for limit in (200, 600, 1000, 2800, 3000):
            for points, expected in ((59995, 60.00), (60005, 60.00), (74995, 75.00)):
                with self.subTest(limit=limit, points=points):
                    person.card_balance = limit * points / 100000
                    person.accounts[0].update(limit=limit, balance=person.card_balance)
                    profile = build_metrics_profile(person, date.today())
                    self.assertEqual(profile["card_utilisation"]["highest_pct"], expected)
                    self.assertEqual(profile["overall_utilisation"]["utilisation"], expected)

    def test_malformed_inputs_report_issues_instead_of_crashing_the_profile(self):
        for key, value in (("card_min_payment", None), ("loan_payments", float("nan")),
                           ("credit_limit", "missing"), ("accounts", [None]),
                           ("monthly_income", float("inf")), ("card_min_payment", -1)):
            with self.subTest(field=key, value=value):
                person = prime()
                setattr(person, key, value)
                self.assertTrue(build_metrics_profile(person, date.today())["data_issues"])
                with self.assertRaises(ValueError):
                    recalculate_score(person)

    def test_interrupted_update_keeps_last_good_record(self):
        self.save(prime())
        before = self.path.read_bytes()
        answers = [self.update_option(), "APP-0012", "3000", EOFError(), "0"]
        with patch("builtins.input", side_effect=answers), redirect_stdout(io.StringIO()):
            run_main_menu(self.path)
        self.assertEqual(self.path.read_bytes(), before)

    def test_recalculation_handles_invalid_container_and_build_error(self):
        person = prime()
        with patch("scoring.credit_scoring.build_metrics_profile", side_effect=TypeError):
            with self.assertRaisesRegex(ValueError, "Malformed"):
                recalculate_score(person)
        person.accounts = None
        with self.assertRaisesRegex(ValueError, "Malformed"):
            recalculate_score(person)
