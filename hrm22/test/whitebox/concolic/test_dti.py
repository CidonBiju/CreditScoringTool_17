import unittest

from metrics.financial_metrics import calculate_dti

# Concolic testing: start from one concrete input, record its path
# condition, negate one condition, solve for a new input, and repeat
# until every branch has been explored.
# Each row: (iteration, condition negated, new concrete input, expected).
VALUE_ITERATIONS = [
    (1, "none (initial concrete input)",
     (3000, "salaried", 900, 200, 1000, 0), 37.67),
    (2, "100*D/A <= 100 -> 100*D/A > 100",
     (3000, "salaried", 3000, 200, 1000, 0), 100.0),
    (3, "B > 0 and M = 0 -> not(B > 0 and M = 0)",
     (3000, "salaried", 900, 200, 1000, 50), 38.33),
    (4, "M <= B -> M > B",
     (3000, "salaried", 900, 200, 20, 25), 37.33),
    (5, "D != 0 -> D = 0",
     (3000, "salaried", 0, 0, 0, 0), 0.0),
    (6, "T = salaried -> T = contract",
     (3000, "contract", 900, 200, 1000, 0), 41.85),
    (7, "T = contract -> T = self_employed",
     (3000, "self_employed", 900, 200, 1000, 0), 44.31),
]

ERROR_ITERATIONS = [
    (8, "T in {salaried, contract, self_employed} -> unknown T",
     (3000, "student", 900, 200, 1000, 0)),
    (9, "B >= 0 -> B < 0", (3000, "salaried", 900, 200, -1, 0)),
    (10, "L >= 0 -> L < 0", (3000, "salaried", 900, -1, 1000, 0)),
    (11, "H >= 0 -> H < 0", (3000, "salaried", -1, 200, 1000, 0)),
    (12, "I > 0 -> I <= 0", (0, "salaried", 900, 200, 1000, 0)),
]


class TestCalculateDtiConcolic(unittest.TestCase):
    """Concolic tests for calculate_dti (US-M2-01).

    Iterations follow the order a concolic tester explores the code:
    the last condition of the current path is negated first.
    """

    # Concolic testing: iterations that return a DTI value
    def test_value_iterations(self):
        for iteration, negated, inputs, expected in VALUE_ITERATIONS:
            with self.subTest(iteration=iteration, negated=negated):
                self.assertEqual(calculate_dti(*inputs), expected)

    # Concolic testing: iterations that end in ValueError
    def test_error_iterations(self):
        for iteration, negated, inputs in ERROR_ITERATIONS:
            with self.subTest(iteration=iteration, negated=negated):
                with self.assertRaises(ValueError):
                    calculate_dti(*inputs)


if __name__ == "__main__":
    unittest.main()