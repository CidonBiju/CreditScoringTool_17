import unittest

from metrics.financial_metrics import calculate_dti


class TestCalculateDtiCategoryPartition(unittest.TestCase):
    """Category partition tests for calculate_dti (US-M2-01).

    Test frames come from dti.tsl in this folder.
    """

    # Equivalence partition: income zero or negative -> error
    def test_income_zero_raises(self):
        with self.assertRaises(ValueError):
            calculate_dti(0, "salaried", 500, 0, 0, 0)

    def test_income_negative_raises(self):
        with self.assertRaises(ValueError):
            calculate_dti(-1000, "salaried", 500, 0, 0, 0)

    # Boundary value: smallest positive income is accepted
    def test_income_just_above_zero(self):
        self.assertEqual(calculate_dti(0.01, "salaried", 0, 0, 0, 0), 0.0)

    # Equivalence partition: each valid income type
    def test_salaried_income(self):
        self.assertEqual(calculate_dti(3000, "salaried", 900, 200, 1000, 0),
                         37.67)

    def test_contract_income(self):
        self.assertEqual(calculate_dti(4000, "contract", 1000, 0, 0, 0),
                         27.78)

    def test_self_employed_income(self):
        self.assertEqual(calculate_dti(4000, "self_employed", 1000, 0, 0, 0),
                         29.41)

    # Equivalence partition: unknown income type -> error
    def test_unknown_income_type_raises(self):
        with self.assertRaises(ValueError):
            calculate_dti(3000, "student", 500, 0, 0, 0)

    # Equivalence partition: one debt value negative -> error
    def test_negative_housing_raises(self):
        with self.assertRaises(ValueError):
            calculate_dti(3000, "salaried", -1, 0, 0, 0)

    def test_negative_loans_raises(self):
        with self.assertRaises(ValueError):
            calculate_dti(3000, "salaried", 0, -1, 0, 0)

    def test_negative_card_balance_raises(self):
        with self.assertRaises(ValueError):
            calculate_dti(3000, "salaried", 0, 0, -1, 0)

    # Equivalence partition: all debts zero -> 0.0
    def test_no_debt(self):
        self.assertEqual(calculate_dti(3000, "salaried", 0, 0, 0, 0), 0.0)

    # Equivalence partition: card minimum missing -> 3% of balance
    def test_card_minimum_missing(self):
        self.assertEqual(calculate_dti(1000, "salaried", 0, 0, 1000, 0), 3.0)

    # Equivalence partition: card minimum given within balance
    def test_card_minimum_within_balance(self):
        self.assertEqual(calculate_dti(1000, "salaried", 0, 0, 1000, 50), 5.0)

    # Equivalence partition: card minimum above balance -> capped at balance
    def test_card_minimum_above_balance(self):
        self.assertEqual(calculate_dti(1000, "salaried", 0, 0, 20, 25), 2.0)

    # Boundary values around the 100% cap
    def test_dti_just_below_100(self):
        self.assertEqual(calculate_dti(1000, "salaried", 999.9, 0, 0, 0),
                         99.99)

    def test_dti_exactly_100(self):
        self.assertEqual(calculate_dti(1000, "salaried", 1000, 0, 0, 0),
                         100.0)

    def test_dti_above_100_is_capped(self):
        self.assertEqual(calculate_dti(1000, "salaried", 1500, 0, 0, 0),
                         100.0)


if __name__ == "__main__":
    unittest.main()