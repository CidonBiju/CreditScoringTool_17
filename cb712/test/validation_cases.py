"""Synthetic loan requests and expected errors for US-M4-02."""

SCORE = "Credit score must be an integer from 300 to 850."
REQUEST = "Loan request must be a dictionary."
AMOUNT = "Loan amount must be a positive finite number."
TERM = "Loan term must be a positive integer in months."
PURPOSE = "Loan purpose must be a non-blank string."


def loan(**fields):
    return {"amount": 1000.0, "term_months": 12, "purpose": "Car", **fields}
