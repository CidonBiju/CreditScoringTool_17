import random
import string
import unittest

from metrics.financial_metrics import calculate_dti

SEED = 0
RUNS = 1000
INCOME_TYPES = ["salaried", "contract", "self_employed"]


class TestCalculateDtiRandom(unittest.TestCase):
    """Random tests for calculate_dti (US-M2-01).

    Inputs are picked uniformly from constrained ranges, with a fixed
    seed so every run uses the same inputs.
    """

    def setUp(self):
        self.rng = random.Random(SEED)

    # Random testing: valid inputs always give a DTI between 0 and 100
    def test_valid_inputs_stay_in_range(self):
        for _ in range(RUNS):
            dti = calculate_dti(
                self.rng.uniform(1, 20000),
                self.rng.choice(INCOME_TYPES),
                self.rng.uniform(0, 5000),
                self.rng.uniform(0, 5000),
                self.rng.uniform(0, 20000),
                self.rng.uniform(0, 1000),
            )
            self.assertGreaterEqual(dti, 0)
            self.assertLessEqual(dti, 100)

    # Random testing: salaried results match the specification formula
    def test_salaried_matches_specification(self):
        for _ in range(RUNS):
            income = self.rng.uniform(1000, 10000)
            housing = self.rng.uniform(0, 2000)
            loans = self.rng.uniform(0, 1000)
            expected = min(round((housing + loans) / income * 100, 2), 100.0)
            self.assertAlmostEqual(
                calculate_dti(income, "salaried", housing, loans, 0, 0),
                expected,
                places=2,
            )

    # Random testing: income of zero or below always raises an error
    def test_non_positive_income_raises(self):
        for _ in range(RUNS):
            with self.assertRaises(ValueError):
                calculate_dti(self.rng.uniform(-20000, 0), "salaried",
                              100, 100, 0, 0)

    # Random testing: a negative debt value always raises an error
    def test_negative_debt_raises(self):
        for _ in range(RUNS):
            debts = [self.rng.uniform(0, 5000) for _ in range(3)]
            debts[self.rng.randrange(3)] = self.rng.uniform(-5000, -0.01)
            with self.assertRaises(ValueError):
                calculate_dti(3000, "salaried", *debts, 0)

    # Random testing: random unknown income types always raise an error
    def test_unknown_income_type_raises(self):
        for _ in range(RUNS):
            income_type = "".join(
                self.rng.choices(string.ascii_lowercase, k=8))
            with self.assertRaises(ValueError):
                calculate_dti(3000, income_type, 100, 100, 0, 0)


if __name__ == "__main__":
    unittest.main()