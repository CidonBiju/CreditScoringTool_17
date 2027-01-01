import unittest

from decision.risk_decision import generate_decision_summary as explain
from ...summary_trace import capture


class TestSummaryConcolic(unittest.TestCase):
    def test_negate_seed_constraints(self):
        terms = dict(amount=100, interest_rate=0, term_months=1)
        _, _, seed = capture(lambda: explain("APPROVE", terms, ["OK"]))
        for predicate, choice, offer, expected in (
                (5, "REJECT", terms, "No loan"), (6, "REFER", terms, "Manual review"),
                (9, "APPROVE", dict(terms, amount=0), None),
                (12, "APPROVE", dict(terms, interest_rate=-1), None),
                (15, "APPROVE", dict(terms, term_months=0), None)):
            with self.subTest(predicate=predicate):
                def replay():
                    if expected is None:
                        with self.assertRaises(ValueError):
                            explain(choice, offer, ["OK"])
                    else:
                        self.assertIn(expected, explain(choice, offer, ["OK"]))

                _, _, paths = capture(replay)
                index = [number for number, _ in seed[0]].index(predicate)
                self.assertEqual(paths[0][:index], seed[0][:index])
                self.assertEqual(paths[0][index][0], predicate)
                self.assertNotEqual(paths[0][index], seed[0][index])
