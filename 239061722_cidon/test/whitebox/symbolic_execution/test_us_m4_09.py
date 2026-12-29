import unittest

from decision.risk_decision import generate_decision_summary as explain
from itertools import product


class TestSummaryConstraints(unittest.TestCase):
    def test_partitions(self):
        # D in {A,J,F,X}, R = valid explanation, T = complete valid terms.
        # Success iff R and (J or F or (A and T)). Only A and T can show an offer.
        for decision, r, t in product(("APPROVE", "REJECT", "REFER", "?"),
                                      (False, True), (False, True)):
            with self.subTest(decision=decision, reasons=r, terms=t):
                terms = dict(amount=1, interest_rate=0, term_months=1) if t else {}
                reasons = ["Evidence"] if r else []
                valid = r and (decision in ("REJECT", "REFER") or
                               (decision == "APPROVE" and t))
                if valid:
                    result = explain(decision, terms, reasons)
                    self.assertEqual("GBP" in result, decision == "APPROVE")
                    self.assertIn("- Evidence", result)
                else:
                    with self.assertRaises(ValueError):
                        explain(decision, terms, reasons)
