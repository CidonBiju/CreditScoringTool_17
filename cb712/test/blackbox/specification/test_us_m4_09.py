import unittest

from decision.risk_decision import generate_decision_summary as explain
from decision.risk_decision import make_lending_decision, recommend_interest_rate


class TestSummarySpecification(unittest.TestCase):
    def test_decision_pipeline(self):
        terms = dict(amount=1200, interest_rate=recommend_interest_rate("Prime", 1200, 12),
                     term_months=12)
        for affordable, review, reasons, expected in (
                (True, False, ["Within limit", "Affordable"], "APPROVE"),
                (False, False, ["Payment too high"], "REJECT"),
                (True, True, ["Verify income"], "REFER")):
            with self.subTest(expected=expected):
                decision = make_lending_decision("Prime", {"affordable": affordable},
                                                 {"suitable": affordable},
                                                 (review, reasons if review else []))
                result = explain(decision, terms, reasons)
                self.assertEqual(result.splitlines()[0], "Decision: " + expected)
                self.assertEqual(result.splitlines()[2:2 + len(reasons)],
                                 ["- " + reason for reason in reasons])
                if expected == "APPROVE":
                    self.assertIn("Amount: GBP 1,200.00", result)
                    self.assertIn("Annual interest rate: 5.00%", result)
                    self.assertIn("Term (months): 12", result)
                else:
                    self.assertNotIn("GBP", result)
                    self.assertIn("No loan" if expected == "REJECT" else "Manual review", result)

    def test_normalise_without_mutating(self):
        reasons = ["  Check\nincome ", "Check ID"]
        result = explain("REFER", {}, reasons)
        self.assertIn("- Check income\n- Check ID", result)
        self.assertEqual(reasons, ["  Check\nincome ", "Check ID"])
