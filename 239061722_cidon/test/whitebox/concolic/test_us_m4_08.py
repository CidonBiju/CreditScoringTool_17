import unittest

from decision.risk_decision import make_lending_decision as decide
from ...lending_trace import capture


class TestLendingConcolic(unittest.TestCase):
    def test_flip_each_routing_guard(self):
        seed = ["Prime", {"affordable": True}, {"suitable": True}, (False, [])]
        outcome, _, paths = capture(lambda: decide(*seed))
        self.assertEqual(outcome, "APPROVE")
        before = paths[0]
        for predicate, index, value, expected in (
                (12, 3, (True, ["cutoff"]), "REFER"), (13, 0, "High Risk", "REFER"),
                (14, 1, {"affordable": False}, "REJECT"),
                (15, 2, {"suitable": False}, "REJECT")):
            with self.subTest(predicate=predicate):
                args = seed.copy()
                args[index] = value
                result, _, traces = capture(lambda: decide(*args))
                after = traces[0]
                pos = [number for number, _ in before].index(predicate)
                self.assertEqual(after[:pos], before[:pos])
                self.assertEqual(after[pos][0], predicate)
                self.assertNotEqual(after[pos][1], before[pos][1])
                self.assertEqual(result, expected)
