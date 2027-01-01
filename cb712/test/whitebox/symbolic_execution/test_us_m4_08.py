import unittest

from decision.risk_decision import make_lending_decision as decide
from itertools import product


class TestLendingConstraints(unittest.TestCase):
    def test_partition_boolean_domain(self):
        # H = high risk, R = review, A = affordable, S = suitable.
        # Solve for approval, then for rejection in the non-referral region.
        universe = set(product([False, True], repeat=4))
        approve = {(False, False, True, True)}
        reject = {(False, False, a, s) for a, s in product([False, True], repeat=2)
                  if not (a and s)}
        refer = universe - approve - reject
        for expected, cases in (("APPROVE", approve), ("REJECT", reject), ("REFER", refer)):
            for h, r, a, s in sorted(cases):
                with self.subTest(h=h, r=r, a=a, s=s):
                    category = "High Risk" if h else "Near Prime"
                    review = (r, ["review"] if r else [])
                    self.assertEqual(decide(category, {"affordable": a},
                                            {"suitable": s}, review), expected)
