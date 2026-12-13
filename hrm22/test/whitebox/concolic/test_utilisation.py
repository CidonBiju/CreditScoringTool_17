import unittest

from metrics.financial_metrics import calculate_overall_utilisation

# Concolic testing: start from one concrete input, record its path
# condition, negate one condition, solve for a new input, and repeat
# until every branch has been explored.
# Each row: (iteration, condition negated, new concrete input, expected).


def acc(acc_type, balance, limit, status="open"):
    return {"id": "A1", "type": acc_type, "balance": balance,
            "limit": limit, "status": status}


VALUE_ITERATIONS = [
    (1, "none (initial concrete input)",
     [acc("credit_card", 500, 2000)],
     {"utilisation": 25.0, "over_limit_accounts": 0}),
    (2, "B <= L -> B > L",
     [acc("credit_card", 2500, 2000)],
     {"utilisation": 100.0, "over_limit_accounts": 1}),
    (3, "B >= 0 -> B < 0",
     [acc("credit_card", -500, 2000)],
     {"utilisation": 0.0, "over_limit_accounts": 0}),
    (4, "T revolving -> T not revolving",
     [acc("loan", 500, 2000)],
     {"utilisation": None, "over_limit_accounts": 0}),
    (5, "S open -> S closed",
     [acc("credit_card", 500, 2000, "closed")],
     {"utilisation": None, "over_limit_accounts": 0}),
    (6, "len > 0 -> len = 0", [],
     {"utilisation": None, "over_limit_accounts": 0}),
    (7, "V = R -> V < R (add a valid card after an invalid one)",
     [acc("credit_card", 500, 0), acc("credit_card", 500, 2000)],
     {"utilisation": 25.0, "over_limit_accounts": 0}),
]

ERROR_ITERATIONS = [
    (8, "L > 0 -> L <= 0", [acc("credit_card", 500, 0)]),
    (9, "L > 0 -> L < 0 (store card)", [acc("store_card", 500, -100)]),
]


class TestOverallUtilisationConcolic(unittest.TestCase):
    """Concolic tests for calculate_overall_utilisation (US-M2-02)."""

    # Concolic testing: each new input returns the expected result
    def test_value_iterations(self):
        for step, negated, accounts, expected in VALUE_ITERATIONS:
            with self.subTest(iteration=step, negated=negated):
                self.assertEqual(calculate_overall_utilisation(accounts),
                                 expected)

    # Concolic testing: inputs that reach the error branch raise
    def test_error_iterations(self):
        for step, negated, accounts in ERROR_ITERATIONS:
            with self.subTest(iteration=step, negated=negated):
                with self.assertRaises(ValueError):
                    calculate_overall_utilisation(accounts)


if __name__ == "__main__":
    unittest.main()
