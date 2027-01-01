import unittest

from decision.risk_decision import generate_decision_summary as explain
from random import Random


class TestRandomSummary(unittest.TestCase):
    def test_seeded_offers(self):
        rng = Random(409)
        for case in range(250):
            choice = rng.choice(("APPROVE", "REJECT", "REFER"))
            pennies = rng.randint(1, 9999999)
            bp = rng.randint(0, 3000)
            months = rng.randint(1, 360)
            terms = dict(amount=pennies / 100, interest_rate=bp / 100, term_months=months)
            with self.subTest(case=case, decision=choice):
                result = explain(choice, terms, ["Reason " + str(case)])
                self.assertIn("Decision: " + choice, result)
                self.assertIn("- Reason " + str(case), result)
                if choice == "APPROVE":
                    self.assertIn(f"GBP {pennies // 100:,}.{pennies % 100:02}", result)
                    self.assertIn(f"{bp // 100}.{bp % 100:02}%", result)
                    self.assertTrue(result.endswith(f"Term (months): {months}"))
                else:
                    for label in ("GBP", "%", "Term (months)"):
                        self.assertNotIn(label, result)
