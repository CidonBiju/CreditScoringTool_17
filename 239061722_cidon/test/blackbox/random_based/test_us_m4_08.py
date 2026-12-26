import unittest

from decision.risk_decision import make_lending_decision as decide
from random import Random


class TestLendingRandom(unittest.TestCase):
    def test_seeded_decisions(self):
        rng = Random(408)
        for _ in range(250):
            category = rng.choice(["Prime", "Near Prime", "Subprime", "High Risk"])
            a, s, r = rng.choices([True, False], k=3)
            review = (r, ["thin file"] if r else [])
            with self.subTest(category=category, a=a, s=s, r=r):
                outcome = decide(category, {"affordable": a}, {"suitable": s}, review)
                expected = {(True, True): "APPROVE", (True, False): "REJECT",
                            (False, True): "REJECT", (False, False): "REJECT"}[a, s]
                if r or category == "High Risk":
                    expected = "REFER"
                self.assertEqual(outcome, expected)
