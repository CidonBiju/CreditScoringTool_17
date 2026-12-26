import unittest

from decision.risk_decision import make_lending_decision as decide


class TestLendingBasis(unittest.TestCase):
    def test_independent_paths(self):
        a, s, clear = {"affordable": True}, {"suitable": True}, (False, [])
        seed = ["Prime", a, s, clear]
        for index, bad in ((0, None), (0, "Other"), (1, None), (1, {"affordable": 1}),
                           (2, []), (2, {}), (3, None), (3, (False,)),
                           (3, (0, [])), (3, (False, None)), (3, (True, []))):
            args = seed.copy()
            args[index] = bad
            with self.subTest(index=index, bad=bad), self.assertRaises(ValueError):
                decide(*args)
        for risk, capacity, fit, review, expected in (
                ("Prime", a, s, (True, ["cutoff"]), "REFER"),
                ("High Risk", a, s, clear, "REFER"),
                ("Prime", {"affordable": False}, s, clear, "REJECT"),
                ("Prime", a, {"suitable": False}, clear, "REJECT"),
                ("Prime", a, s, clear, "APPROVE")):
            with self.subTest(risk=risk, capacity=capacity, fit=fit, review=review):
                self.assertEqual(decide(risk, capacity, fit, review), expected)
