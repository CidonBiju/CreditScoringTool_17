import unittest

from decision.risk_decision import generate_decision_summary as explain


class TestSummaryPaths(unittest.TestCase):
    def test_basis(self):
        terms = dict(amount=1000, interest_rate=5, term_months=12)
        for choice, offer, reasons in (
                ("UNKNOWN", terms, ["OK"]), ("APPROVE", terms, None),
                ("APPROVE", terms, []), ("APPROVE", terms, [" "]),
                ("APPROVE", None, ["OK"]), ("APPROVE", {}, ["OK"]),
                ("APPROVE", dict(terms, amount=0), ["OK"]),
                ("APPROVE", dict(terms, amount=float("inf")), ["OK"]),
                ("APPROVE", dict(terms, interest_rate=None), ["OK"]),
                ("APPROVE", dict(terms, interest_rate=-1), ["OK"]),
                ("APPROVE", dict(terms, interest_rate=float("inf")), ["OK"]),
                ("APPROVE", dict(terms, term_months=True), ["OK"]),
                ("APPROVE", dict(terms, term_months=0), ["OK"])):
            with self.subTest(choice=choice, offer=offer, reasons=reasons):
                with self.assertRaises(ValueError):
                    explain(choice, offer, reasons)
        for choice, expected in (("REJECT", "No loan"), ("REFER", "Manual review"),
                                 ("APPROVE", "GBP 1,000.00")):
            with self.subTest(choice=choice):
                self.assertIn(expected, explain(choice, terms, ["Reason"]))
