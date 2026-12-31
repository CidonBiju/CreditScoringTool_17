"""Shared data model: the CreditApplicant class used by every module.

Owner: Ashvin (Module 1). Other modules read these attributes, so any
change to an attribute name must be agreed with the whole group.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any, Optional


REVOLVING_TYPES = ("credit_card", "store_card", "overdraft")


def check_account_details(accounts: list, today: date, credit_limit=None) -> None:
    """Check itemised accounts before entry or scoring, including imported records."""
    total = Decimal(0)
    for index, account in enumerate(accounts, start=1):
        label = f"Account {index}"
        if not isinstance(account, dict):
            raise ValueError(f"{label} must be a dictionary.")
        opened = account.get("opened")
        closed = account.get("closed")
        status = account.get("status") or ("closed" if closed else "open")
        if status not in ("open", "closed") or (status == "closed") != bool(closed):
            raise ValueError(f"{label} status and closed date disagree.")
        if isinstance(opened, str):
            opened = date.fromisoformat(opened)
        if isinstance(closed, str):
            closed = date.fromisoformat(closed)
        if (opened and opened > today) or (closed and closed > today):
            raise ValueError(f"{label} dates cannot be in the future.")
        if opened and closed and closed < opened:
            raise ValueError(f"{label} closed before it opened.")
        if status == "open" and account.get("type") in REVOLVING_TYPES:
            balance = account.get("balance", account.get("current_balance"))
            if type(balance) not in (int, float) or not 0 <= balance < float("inf"):
                raise ValueError(f"{label} needs a valid balance.")
            limit = account.get("limit", account.get("credit_limit"))
            if type(limit) not in (int, float) or not 0 < limit < float("inf"):
                raise ValueError(f"{label} needs a positive credit limit.")
            total += Decimal(str(limit))
    if accounts and credit_limit is not None:
        if type(credit_limit) not in (int, float) or not 0 <= credit_limit < float("inf"):
            raise ValueError("Invalid total credit limit.")
        if total != Decimal(str(credit_limit)):
            raise ValueError("Total credit limit must match open revolving accounts.")


class CreditApplicant:
    """One loan applicant and all of their financial data.

    Attributes:
        applicant_id: Unique applicant ID.
        name: Applicant's full name.
        age: Age in whole years.
        monthly_income: Gross monthly income in GBP.
        income_type: "salaried", "contract" or "self_employed".
        monthly_expenses: Living costs excluding housing and debt payments.
        credit_limit: Reported limit across open revolving accounts.
        total_debt: Total outstanding debt, not a monthly payment.
        housing_payment: Monthly rent or mortgage payment in GBP.
        loan_payments: Total monthly loan payments in GBP.
        card_balance: Total credit card balance in GBP.
        card_min_payment: Monthly credit card minimum payment in GBP.
        accounts: List of account dicts with keys "id", "type",
            "balance", "limit", "status", "opened" and "closed".
        payment_records: List of payment status codes, newest month first
            (ON_TIME, LATE_30, LATE_60, LATE_90, MISSED, DEFAULT,
            NO_PAYMENT_DUE).
        public_records: List of dicts with keys "type", "date",
            "satisfied" and "discharged".
        searches: List of credit search dicts with keys "date" and "kind".
        score_history: List of past scores, newest first, as dicts with
            keys "month" (e.g. "2026-11") and "score".
    """

    def __init__(
        self,
        applicant_id: str,
        name: str,
        age: int,
        monthly_income: float = 0.0,
        income_type: str = "salaried",
        housing_payment: float = 0.0,
        loan_payments: float = 0.0,
        card_balance: float = 0.0,
        card_min_payment: float = 0.0,
        accounts: Optional[list[dict[str, Any]]] = None,
        payment_records: Optional[list[str]] = None,
        public_records: Optional[list[dict[str, Any]]] = None,
        searches: Optional[list[dict[str, Any]]] = None,
        score_history: Optional[list[dict[str, Any]]] = None,
        monthly_expenses: Optional[float] = 0.0,
        credit_limit: Optional[float] = None,
        total_debt: Optional[float] = None,
    ) -> None:
        self.applicant_id = applicant_id
        self.name = name
        self.age = age
        self.monthly_income = monthly_income
        self.income_type = income_type
        self.monthly_expenses = monthly_expenses
        self.credit_limit = credit_limit
        self.total_debt = total_debt
        self.housing_payment = housing_payment
        self.loan_payments = loan_payments
        self.card_balance = card_balance
        self.card_min_payment = card_min_payment
        self.accounts = list(accounts) if accounts is not None else []
        self.payment_records = (
            list(payment_records) if payment_records is not None else []
        )
        self.public_records = (
            list(public_records) if public_records is not None else []
        )
        self.searches = list(searches) if searches is not None else []
        self.score_history = (
            list(score_history) if score_history is not None else []
        )
