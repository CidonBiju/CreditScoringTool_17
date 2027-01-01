import unittest

from decision.risk_decision import generate_decision_summary as explain


class TestSummaryBoundaries(unittest.TestCase):
    def test_offer_limits(self):
        for key, values in (
                ("amount", [(0, False), (0.009, False), (0.01, True), (0.02, True)]),
                ("interest_rate", [(-0.01, False), (0, True), (0.01, True)]),
                ("term_months", [(0, False), (1, True), (2, True), (1.5, False)])):
            for value, valid in values + [(True, False), (float("inf"), False),
                                          (float("nan"), False), (None, False)]:
                with self.subTest(key=key, value=value):
                    terms = dict(amount=1, interest_rate=5, term_months=12)
                    terms[key] = value
                    if valid:
                        self.assertIn("Recommended loan terms", explain("APPROVE", terms, ["OK"]))
                    else:
                        with self.assertRaises(ValueError):
                            explain("APPROVE", terms, ["OK"])

    def test_invalid_reasons(self):
        for reasons in ([], [" "], ["OK", None], "OK", [""], [3]):
            with self.subTest(reasons=reasons), self.assertRaises(ValueError):
                explain("REFER", {}, reasons)
