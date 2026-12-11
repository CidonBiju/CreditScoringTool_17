import unittest

from metrics.financial_metrics import calculate_dti

# Symbolic inputs: I = monthly_income, T = income_type, H = housing_payment,
# L = loan_payments, B = card_balance, M = card_min_payment.
# A = adjusted income (I, 0.90*I or 0.85*I), M' = card minimum after the
# card rules, D = H + L + M' (total debt).
# Each row is one feasible path of the symbolic execution tree:
# (path id, path condition, concrete inputs solving it, expected result).
ERROR_PATHS = [
    ("P1", "I <= 0", (0, "salaried", 0, 0, 0, 0)),
    ("P2", "I > 0 and H < 0", (1000, "salaried", -1, 0, 0, 0)),
    ("P3", "I > 0 and H >= 0 and L < 0", (1000, "salaried", 0, -1, 0, 0)),
    ("P4", "I > 0 and H >= 0 and L >= 0 and B < 0",
     (1000, "salaried", 0, 0, -1, 0)),
    ("P5", "valid numbers and T not in {self_employed, contract, salaried}",
     (1000, "student", 0, 0, 0, 0)),
]

VALUE_PATHS = [
    # A = I (salaried)
    ("P6", "T = salaried and B > 0 and M = 0 and 100*D/A <= 100",
     (1000, "salaried", 100, 0, 1000, 0), 13.0),
    ("P7", "T = salaried and B > 0 and M = 0 and 100*D/A > 100",
     (1000, "salaried", 1000, 0, 1000, 0), 100.0),
    ("P8", "T = salaried and not(B > 0 and M = 0) and M > B "
           "and 100*D/A <= 100",
     (1000, "salaried", 100, 0, 20, 25), 12.0),
    ("P9", "T = salaried and not(B > 0 and M = 0) and M > B "
           "and 100*D/A > 100",
     (1000, "salaried", 1000, 0, 20, 25), 100.0),
    ("P10", "T = salaried and not(B > 0 and M = 0) and M <= B and D = 0",
     (1000, "salaried", 0, 0, 0, 0), 0.0),
    ("P11", "T = salaried and not(B > 0 and M = 0) and M <= B and D != 0 "
            "and 100*D/A <= 100",
     (1000, "salaried", 100, 0, 1000, 50), 15.0),
    ("P12", "T = salaried and not(B > 0 and M = 0) and M <= B and D != 0 "
            "and 100*D/A > 100",
     (1000, "salaried", 1000, 0, 1000, 50), 100.0),
    # A = 0.90 * I (contract)
    ("P13", "T = contract and B > 0 and M = 0 and 100*D/A <= 100",
     (1000, "contract", 60, 0, 1000, 0), 10.0),
    ("P14", "T = contract and B > 0 and M = 0 and 100*D/A > 100",
     (1000, "contract", 900, 0, 1000, 0), 100.0),
    ("P15", "T = contract and not(B > 0 and M = 0) and M > B "
            "and 100*D/A <= 100",
     (1000, "contract", 70, 0, 20, 25), 10.0),
    ("P16", "T = contract and not(B > 0 and M = 0) and M > B "
            "and 100*D/A > 100",
     (1000, "contract", 900, 0, 20, 25), 100.0),
    ("P17", "T = contract and not(B > 0 and M = 0) and M <= B and D = 0",
     (1000, "contract", 0, 0, 0, 0), 0.0),
    ("P18", "T = contract and not(B > 0 and M = 0) and M <= B and D != 0 "
            "and 100*D/A <= 100",
     (1000, "contract", 40, 0, 1000, 50), 10.0),
    ("P19", "T = contract and not(B > 0 and M = 0) and M <= B and D != 0 "
            "and 100*D/A > 100",
     (1000, "contract", 900, 0, 1000, 50), 100.0),
    # A = 0.85 * I (self_employed)
    ("P20", "T = self_employed and B > 0 and M = 0 and 100*D/A <= 100",
     (1000, "self_employed", 55, 0, 1000, 0), 10.0),
    ("P21", "T = self_employed and B > 0 and M = 0 and 100*D/A > 100",
     (1000, "self_employed", 850, 0, 1000, 0), 100.0),
    ("P22", "T = self_employed and not(B > 0 and M = 0) and M > B "
            "and 100*D/A <= 100",
     (1000, "self_employed", 65, 0, 20, 25), 10.0),
    ("P23", "T = self_employed and not(B > 0 and M = 0) and M > B "
            "and 100*D/A > 100",
     (1000, "self_employed", 850, 0, 20, 25), 100.0),
    ("P24", "T = self_employed and not(B > 0 and M = 0) and M <= B "
            "and D = 0",
     (1000, "self_employed", 0, 0, 0, 0), 0.0),
    ("P25", "T = self_employed and not(B > 0 and M = 0) and M <= B "
            "and D != 0 and 100*D/A <= 100",
     (1000, "self_employed", 35, 0, 1000, 50), 10.0),
    ("P26", "T = self_employed and not(B > 0 and M = 0) and M <= B "
            "and D != 0 and 100*D/A > 100",
     (1000, "self_employed", 850, 0, 1000, 50), 100.0),
]


class TestCalculateDtiSymbolicExecution(unittest.TestCase):
    """Symbolic execution tests for calculate_dti (US-M2-01).

    The function has 26 feasible paths. Each test input was solved from
    one path condition of the symbolic execution tree, so every feasible
    path is executed exactly once.
    """

    # Symbolic execution: paths that end in ValueError
    def test_error_paths(self):
        for path_id, condition, inputs in ERROR_PATHS:
            with self.subTest(path=path_id, condition=condition):
                with self.assertRaises(ValueError):
                    calculate_dti(*inputs)

    # Symbolic execution: paths that return a DTI value
    def test_value_paths(self):
        for path_id, condition, inputs, expected in VALUE_PATHS:
            with self.subTest(path=path_id, condition=condition):
                self.assertEqual(calculate_dti(*inputs), expected)


if __name__ == "__main__":
    unittest.main()