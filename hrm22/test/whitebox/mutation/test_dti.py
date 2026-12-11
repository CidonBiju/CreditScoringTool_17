import unittest

from metrics.financial_metrics import calculate_dti


class TestCalculateDtiMutation(unittest.TestCase):
    """Mutation tests for calculate_dti (US-M2-01).

    Each test is designed to kill one mutant: a small change to the code
    (ROR, AOR, COR or a removed call) that a real programmer could make.
    """

    # Kills ROR mutant: monthly_income <= 0 -> monthly_income < 0
    def test_kills_income_boundary_mutant(self):
        with self.assertRaises(ValueError):
            calculate_dti(0, "salaried", 100, 0, 0, 0)

    # Kills ROR mutant: housing_payment < 0 -> housing_payment <= 0
    def test_kills_housing_boundary_mutant(self):
        self.assertEqual(calculate_dti(1000, "salaried", 0, 100, 0, 0), 10.0)

    # Kills ROR mutant: loan_payments < 0 -> loan_payments <= 0
    def test_kills_loans_boundary_mutant(self):
        self.assertEqual(calculate_dti(1000, "salaried", 100, 0, 0, 0), 10.0)

    # Kills ROR mutant: card_balance < 0 -> card_balance <= 0
    def test_kills_card_balance_boundary_mutant(self):
        self.assertEqual(calculate_dti(1000, "salaried", 100, 100, 0, 0),
                         20.0)

    # Kills AOR mutant: monthly_income * 0.85 -> monthly_income / 0.85
    def test_kills_self_employed_operator_mutant(self):
        self.assertEqual(calculate_dti(2000, "self_employed", 850, 0, 0, 0),
                         50.0)

    # Kills AOR mutant: monthly_income * 0.90 -> monthly_income / 0.90
    def test_kills_contract_operator_mutant(self):
        self.assertEqual(calculate_dti(2000, "contract", 900, 0, 0, 0), 50.0)

    # Kills COR mutant: card_balance > 0 and ... -> card_balance > 0 or ...
    def test_kills_card_minimum_and_or_mutant(self):
        self.assertEqual(calculate_dti(1000, "salaried", 0, 0, 1000, 50), 5.0)

    # Kills AOR mutant: card_balance * 0.03 -> card_balance / 0.03
    def test_kills_card_minimum_operator_mutant(self):
        self.assertEqual(calculate_dti(1000, "salaried", 0, 0, 1000, 0), 3.0)

    # Kills SVR mutant: card_min_payment = card_balance -> = 0
    def test_kills_minimum_cap_value_mutant(self):
        self.assertEqual(calculate_dti(1000, "salaried", 0, 0, 20, 25), 2.0)

    # Kills AOR mutant: housing_payment + loan_payments -> housing - loans
    def test_kills_total_debt_operator_mutant(self):
        self.assertEqual(calculate_dti(1000, "salaried", 200, 100, 0, 0),
                         30.0)

    # Kills ROR mutant: total_debt == 0 -> total_debt != 0
    def test_kills_total_debt_zero_mutant(self):
        self.assertEqual(calculate_dti(1000, "salaried", 0, 0, 0, 0), 0.0)

    # Kills AOR mutant: total_debt / adjusted_income -> total_debt * ...
    def test_kills_division_operator_mutant(self):
        self.assertEqual(calculate_dti(2000, "salaried", 500, 0, 0, 0), 25.0)

    # Kills ROR mutant: dti > 100 -> dti < 100
    def test_kills_cap_direction_mutant(self):
        self.assertEqual(calculate_dti(1000, "salaried", 1500, 0, 0, 0),
                         100.0)

    # Kills mutant that removes round(dti, 2)
    def test_kills_missing_rounding_mutant(self):
        self.assertEqual(calculate_dti(3000, "salaried", 1000, 0, 0, 0),
                         33.33)


if __name__ == "__main__":
    unittest.main()