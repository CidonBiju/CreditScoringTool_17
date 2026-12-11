import unittest

from metrics.financial_metrics import calculate_dti


class TestCalculateDtiConditions(unittest.TestCase):
    """Condition tests for calculate_dti (US-M2-01).

    Each condition is evaluated as both True and False at least once,
    including both parts of the compound card minimum condition.
    """

    # Condition testing: every validation condition False (valid input)
    def test_all_validation_conditions_false(self):
        self.assertEqual(calculate_dti(2000, "salaried", 500, 100, 0, 0),
                         30.0)

    # Condition testing: monthly_income <= 0 True
    def test_income_condition_true(self):
        with self.assertRaises(ValueError):
            calculate_dti(-5, "salaried", 0, 0, 0, 0)

    # Condition testing: housing_payment < 0 True
    def test_housing_condition_true(self):
        with self.assertRaises(ValueError):
            calculate_dti(2000, "salaried", -5, 0, 0, 0)

    # Condition testing: loan_payments < 0 True
    def test_loans_condition_true(self):
        with self.assertRaises(ValueError):
            calculate_dti(2000, "salaried", 0, -5, 0, 0)

    # Condition testing: card_balance < 0 True
    def test_card_balance_condition_true(self):
        with self.assertRaises(ValueError):
            calculate_dti(2000, "salaried", 0, 0, -5, 0)

    # Condition testing: income_type == "self_employed" True
    def test_self_employed_condition_true(self):
        self.assertEqual(calculate_dti(2000, "self_employed", 850, 0, 0, 0),
                         50.0)

    # Condition testing: income_type == "contract" True
    def test_contract_condition_true(self):
        self.assertEqual(calculate_dti(2000, "contract", 900, 0, 0, 0), 50.0)

    # Condition testing: income_type != "salaried" True
    def test_unknown_type_condition_true(self):
        with self.assertRaises(ValueError):
            calculate_dti(2000, "retired", 0, 0, 0, 0)

    # Condition testing: card_balance > 0 True and card_min_payment == 0 True
    def test_card_balance_positive_minimum_zero(self):
        self.assertEqual(calculate_dti(1000, "salaried", 0, 0, 1000, 0), 3.0)

    # Condition testing: card_balance > 0 True and card_min_payment == 0 False
    def test_card_balance_positive_minimum_given(self):
        self.assertEqual(calculate_dti(1000, "salaried", 0, 0, 1000, 40), 4.0)

    # Condition testing: card_balance > 0 False and card_min_payment == 0 True
    def test_card_balance_zero_minimum_zero(self):
        self.assertEqual(calculate_dti(1000, "salaried", 100, 0, 0, 0), 10.0)

    # Condition testing: card_min_payment > card_balance True
    def test_minimum_above_balance_condition_true(self):
        self.assertEqual(calculate_dti(1000, "salaried", 0, 0, 10, 50), 1.0)

    # Condition testing: total_debt == 0 True
    def test_total_debt_zero_condition_true(self):
        self.assertEqual(calculate_dti(1000, "salaried", 0, 0, 0, 0), 0.0)

    # Condition testing: dti > 100 True
    def test_dti_over_100_condition_true(self):
        self.assertEqual(calculate_dti(1000, "salaried", 2000, 0, 0, 0),
                         100.0)


if __name__ == "__main__":
    unittest.main()