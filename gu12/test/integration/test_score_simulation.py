"""#12 integration with storage, recalculation, score caps and the applicant demo."""

import subprocess
import sys
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from gu12.test.simulation_cases import applicant, card
from ingestion.applicant_storage import (
    load_applicant_records, parse_applicant_records, save_applicant_record, serialize_applicant,
)
from scoring.credit_scoring import recalculate_score, simulate_card_payoff


class PayoffIntegration(unittest.TestCase):
    def test_saved_applicant_matches_explicit_payoff_and_stays_unchanged(self):
        person = applicant(card("A", 400, 600), card("B", 200, 400))
        with TemporaryDirectory() as directory:
            path = Path(directory) / "example.txt"
            self.assertTrue(save_applicant_record(serialize_applicant(person), path))
            original = path.read_bytes()
            people, skipped = parse_applicant_records(load_applicant_records(path))
            self.assertEqual(skipped, [])
            before = deepcopy(vars(people[0]))
            result = simulate_card_payoff(people[0], "A")
            paid = applicant(card("A", 0, 600), card("B", 200, 400), minimum=10)
            self.assertEqual(result["simulated_score"], recalculate_score(paid)["score"])
            self.assertEqual(result["change"], 56)
            self.assertEqual(vars(people[0]), before)
            self.assertEqual(path.read_bytes(), original)

    def test_payoff_can_reach_but_cannot_bypass_cap(self):
        person = applicant(card("A", 1000, 1000))
        person.payment_records[-1] = "MISSED"
        self.assertEqual(simulate_card_payoff(person, "A"),
                         {"current_score": 553, "simulated_score": 599, "change": 46})

    def test_unscorable_file_rejects_even_zero_balance(self):
        person = applicant(card("A", 0, 1000), minimum=0)
        person.monthly_income = 0
        with self.assertRaisesRegex(ValueError, "debt-to-income"):
            simulate_card_payoff(person, "A")

    def test_applicant_demo(self):
        run = subprocess.run([sys.executable, "-B", "-m", "gu12.demo_score_simulation"],
                             cwd=Path(__file__).resolve().parents[3], capture_output=True,
                             text=True, check=True, timeout=15)
        self.assertEqual(run.stdout.splitlines()[1:], [
            "Pay off A (GBP 400) | Current 630 | Simulated 686 | Change +56",
            "Pay off B (GBP 200) | Current 630 | Simulated 658 | Change +28",
            "Original total GBP 600 | Minimum GBP 30",
        ])

    def test_reloaded_ineligible_cards_do_not_change_the_file(self):
        closed = card("OLD", 0, 500)
        closed.update(status="closed", closed="2024-01-01")
        person = applicant(closed, card("BAD", 40, 0), card("OPEN", 0, 1000))
        with TemporaryDirectory() as directory:
            path = Path(directory) / "cards.txt"
            self.assertTrue(save_applicant_record(serialize_applicant(person), path))
            original = path.read_bytes()
            people, skipped = parse_applicant_records(load_applicant_records(path))
            self.assertEqual(skipped, [])
            for key, reason in (("", "non-blank"), ("NEW", "exactly one"),
                                ("OLD", "open credit card"), ("BAD", "credit limit")):
                with self.subTest(key=key), self.assertRaisesRegex(ValueError, reason):
                    simulate_card_payoff(people[0], key)
            # A different card with debt and no limit also invalidates the baseline (#100).
            with self.assertRaisesRegex(ValueError, "utilisation"):
                simulate_card_payoff(people[0], "OPEN")
            self.assertEqual(path.read_bytes(), original)
            people[0].accounts[1]["limit"] = 500
            self.assertEqual(simulate_card_payoff(people[0], "OPEN")["change"], 0)
            self.assertEqual(path.read_bytes(), original)
