import unittest

from metrics.financial_metrics import calculate_dti


class TestCalculateDtiStatementBranch(unittest.TestCase):


    # Branch: monthly_income <= 0 is True
    def test_income_not_positive(self):
        with self.assertRaises(ValueError):
            calculate_dti(0, "salaried", 0, 0, 0, 0)

    # Branch: housing_payment < 0 is True
    def test_housing_negative(self):
        with self.assertRaises(ValueError):
            calculate_dti(1000, "salaried", -1, 0, 0, 0)

    # Branch: loan_payments < 0 is True
    def test_loans_negative(self):
        with self.assertRaises(ValueError):
            calculate_dti(1000, "salaried", 0, -1, 0, 0)

    # Branch: card_balance < 0 is True
    def test_card_balance_negative(self):
        with self.assertRaises(ValueError):
            calculate_dti(1000, "salaried", 0, 0, -1, 0)

    # Branch: income_type != "salaried" is True (unknown type)
    def test_unknown_income_type(self):
        with self.assertRaises(ValueError):
            calculate_dti(1000, "student", 0, 0, 0, 0)

    # Branches: self_employed True, card minimum missing True,
    # minimum above balance False, total_debt == 0 False, dti > 100 False
    def test_self_employed_with_missing_card_minimum(self):
        self.assertEqual(
            calculate_dti(4000, "self_employed", 1000, 0, 1000, 0), 30.29)

    # Branches: contract True, card minimum missing False,
    # minimum above balance True
    def test_contract_with_minimum_above_balance(self):
        self.assertEqual(calculate_dti(1000, "contract", 0, 0, 20, 25), 2.22)

    # Branches: salaried (else) taken, total_debt == 0 True
    def test_salaried_no_debt(self):
        self.assertEqual(calculate_dti(1000, "salaried", 0, 0, 0, 0), 0.0)

    # Branch: monthly_debt_payments rejects a negative minimum payment
    def test_card_min_payment_negative(self):
        with self.assertRaises(ValueError):
            calculate_dti(1000, "salaried", 0, 0, 0, -1)


    # Branch: dti > 100 True
    def test_dti_capped_at_100(self):
        self.assertEqual(calculate_dti(1000, "salaried", 1500, 0, 0, 0),
                         100.0)


if __name__ == "__main__":
    unittest.main()