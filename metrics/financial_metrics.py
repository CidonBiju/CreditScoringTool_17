
from datetime import date
from decimal import Decimal, DecimalException, ROUND_HALF_EVEN

from ingestion.credit_applicant import CreditApplicant, REVOLVING_TYPES, check_account_details

def _to_date(value) -> date:
    if isinstance(value, date):
        return value
    return date.fromisoformat(value)


def _months_between(start: date, end: date) -> int:
    months = (end.year - start.year) * 12 + (end.month - start.month)
    if end.day < start.day:
        months -= 1
    return months



# ---------------------------------------------------------------------------
# Sprint 1
# ---------------------------------------------------------------------------

def monthly_debt_payments(housing_payment: float, loan_payments: float,
                          card_balance: float, card_min_payment: float) -> float:
    """Existing payments shared by DTI and repayment affordability."""
    # Sum in decimal so equivalent payment splits agree at the 40% boundary.
    for amount in (housing_payment, loan_payments, card_balance, card_min_payment):
        if type(amount) not in (int, float) or not 0 <= amount < float("inf"):
            raise ValueError("Debt payments and balances must be finite and non-negative.")
    balance = Decimal(str(card_balance))
    minimum = Decimal(str(card_min_payment))
    if balance > 0 and minimum == 0:
        minimum = balance * Decimal("0.03")
    total = Decimal(str(housing_payment)) + Decimal(str(loan_payments)) + min(minimum, balance)
    return float(total)


def calculate_dti(monthly_income: float, income_type: str,
                  housing_payment: float, loan_payments: float,
                  card_balance: float, card_min_payment: float) -> float:

    if type(monthly_income) not in (int, float) or not 0 < monthly_income < float("inf"):
        raise ValueError("monthly_income must be greater than 0")
    if housing_payment < 0:
        raise ValueError("housing_payment cannot be negative")
    if loan_payments < 0:
        raise ValueError("loan_payments cannot be negative")
    if card_balance < 0:
        raise ValueError("card_balance cannot be negative")

    adjusted_income = Decimal(str(monthly_income))
    if income_type == "self_employed":
        adjusted_income *= Decimal("0.85")
    elif income_type == "contract":
        adjusted_income *= Decimal("0.90")
    elif income_type != "salaried":
        raise ValueError(f"Unknown income_type: {income_type}")

    total_debt = monthly_debt_payments(housing_payment, loan_payments, card_balance, card_min_payment)
    if total_debt == 0:
        return 0.0

    # Round only the final percentage. Equivalent debts must agree at cutoffs.
    dti = Decimal(str(total_debt)) * 100 / adjusted_income
    if dti > 100:
        return 100.0
    return _rounded_percentage(dti)


def _rounded_percentage(value: Decimal) -> float:
    return float(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN))


def calculate_overall_utilisation(accounts: list) -> dict:
    """US-M2-02: Overall utilisation across open revolving accounts."""
    if not accounts:
        return {"utilisation": None, "over_limit_accounts": 0}

    total_balance = Decimal(0)
    total_limit = Decimal(0)
    over_limit = 0
    revolving = 0
    invalid = 0

    for account in accounts:
        if account["status"] == "closed":
            continue
        if account["type"] not in REVOLVING_TYPES:
            continue
        revolving += 1
        limit = account["limit"]
        if limit <= 0:
            invalid += 1
            continue
        balance = account["balance"]
        if balance < 0:
            balance = 0
        if balance > limit:
            over_limit += 1
        total_balance += Decimal(str(balance))
        total_limit += Decimal(str(limit))

    if revolving > 0 and invalid == revolving:
        raise ValueError("no revolving account has a valid limit")
    if total_limit == 0:
        return {"utilisation": None, "over_limit_accounts": over_limit}

    utilisation = min(total_balance * 100 / total_limit, Decimal(100))
    return {"utilisation": _rounded_percentage(utilisation),
            "over_limit_accounts": over_limit}

def evaluate_payment_history(payment_records: list) -> dict:
    """US-M2-03: Weighted payment consistency score (newest month first)."""
    if not payment_records:
        return {"consistency_score": None, "severe_events": 0}

    earned = 0.0
    possible = 0.0
    severe = 0

    for month, status in enumerate(payment_records[:72]):
        if month < 12:
            weight = 2
        else:
            weight = 1

        if status == "NO_PAYMENT_DUE":
            continue
        if status == "ON_TIME":
            earned += weight
        elif status == "LATE_30":
            earned += weight / 2
        elif status in ("MISSED", "DEFAULT"):
            severe += 1
        elif status not in ("LATE_60", "LATE_90"):
            raise ValueError(f"Unknown payment status: {status}")
        possible += weight

    if possible == 0:
        return {"consistency_score": None, "severe_events": severe}
    return {"consistency_score": round(earned / possible * 100, 2),
            "severe_events": severe}


# ---------------------------------------------------------------------------
# Sprint 2
# ---------------------------------------------------------------------------

def calculate_credit_history_age(accounts: list, today: date) -> dict:
    """US-M2-04: Oldest and average account age in months."""
    if not accounts:
        return {"oldest_months": 0, "average_months": 0.0, "thin_file": True}

    today = _to_date(today)
    ages = []

    for account in accounts:
        if account.get("opened") is None:
            continue
        opened = _to_date(account["opened"])
        if opened > today:
            raise ValueError("account opened in the future")
        if account.get("closed") is not None:
            closed = _to_date(account["closed"])
            if closed < opened:
                raise ValueError("account closed before it was opened")
            if _months_between(closed, today) > 72:
                continue
        ages.append(_months_between(opened, today))

    if not ages:
        return {"oldest_months": 0, "average_months": 0.0, "thin_file": True}

    oldest = max(ages)
    average = round(sum(ages) / len(ages), 2)
    thin_file = len(ages) < 3 or oldest < 6
    return {"oldest_months": oldest, "average_months": average,
            "thin_file": thin_file}


def analyse_card_utilisation(cards: list) -> dict:
    """US-M2-05: Per-card utilisation and the worst card."""
    result = {"highest_pct": None, "highest_card_id": None,
              "cards_over_30": 0, "cards_over_75": 0, "over_limit": 0,
              "single_card_maxed": False}
    if not cards:
        return result

    valid = 0
    for card in cards:
        if card["status"] == "closed":
            continue
        limit = card["limit"]
        if limit <= 0:
            continue
        balance = card["balance"]
        if balance < 0:
            balance = 0
        # Compare before rounding so even a penny over the limit is counted.
        pct = Decimal(str(balance)) * 100 / Decimal(str(limit))
        valid += 1

        if pct > 100:
            result["over_limit"] += 1
        if pct > 75:
            result["cards_over_75"] += 1
        if pct > 30:
            result["cards_over_30"] += 1
        if result["highest_pct"] is None or pct > result["highest_pct"]:
            result["highest_pct"] = pct
            result["highest_card_id"] = card["id"]

    if valid == 1 and result["highest_pct"] > 90:
        result["single_card_maxed"] = True
    if valid:
        result["highest_pct"] = _rounded_percentage(result["highest_pct"])
    return result


LATE_CODES = ("LATE_30", "LATE_60", "LATE_90", "MISSED", "DEFAULT")
SERIOUS_CODES = ("LATE_90", "DEFAULT")


def detect_delinquency_patterns(payment_records: list) -> dict:
    """US-M2-06: Late-payment streaks and recent delinquency."""
    result = {"longest_late_streak": 0, "months_since_last_late": None,
              "recovered": False, "repeat_serious": False}
    if not payment_records:
        return result

    streak = 0
    longest = 0
    serious = 0

    for month, status in enumerate(payment_records):
        if status == "NO_PAYMENT_DUE":
            continue
        if status == "ON_TIME":
            streak = 0
            continue
        if status not in LATE_CODES:
            raise ValueError(f"Unknown payment status: {status}")
        streak += 1
        if streak > longest:
            longest = streak
        if result["months_since_last_late"] is None:
            result["months_since_last_late"] = month
        if status in SERIOUS_CODES:
            serious += 1

    result["longest_late_streak"] = longest
    last_late = result["months_since_last_late"]
    if last_late is not None and last_late >= 6:
        result["recovered"] = True
    if serious >= 2:
        result["repeat_serious"] = True
    return result


# ---------------------------------------------------------------------------
# Sprint 3
# ---------------------------------------------------------------------------

def assess_negative_records(public_records: list, today: date) -> dict:
    """US-M2-07: Count and rank negative records still visible after 6 years."""
    result = {"active_count": 0, "max_severity": 0,
              "most_severe_label": None, "months_since_most_recent": None}
    if not public_records:
        return result
    today = _to_date(today)
    for record in public_records:
        recorded = _to_date(record["date"])
        if recorded > today:
            raise ValueError("record dated in the future")
        record_type = record.get("type")
        if record_type == "CCJ":
            if record.get("satisfied"):
                severity, label = 1, "CCJ (satisfied)"
            else:
                severity, label = 2, "CCJ (unsatisfied)"
        elif record_type == "DEFAULT":
            severity, label = 2, "Default"
        elif record_type == "IVA":
            severity, label = 3, "IVA"
        elif record_type == "BANKRUPTCY":
            if record.get("discharged"):
                severity, label = 3, "Bankruptcy (discharged)"
            else:
                severity, label = 4, "Bankruptcy (undischarged)"
        else:
            raise ValueError(f"unknown record type: {record_type}")
        age = _months_between(recorded, today)
        if age >= 72:
            continue
        result["active_count"] += 1
        if severity > result["max_severity"]:
            result["max_severity"] = severity
            result["most_severe_label"] = label
        if (result["months_since_most_recent"] is None
                or age < result["months_since_most_recent"]):
            result["months_since_most_recent"] = age
    return result


def calculate_recent_credit_activity(searches: list, accounts: list,
                                     today: date) -> dict:
    """US-M2-08: Count recent hard searches and newly opened accounts."""
    today = _to_date(today)
    result = {"hard_searches_6m": 0, "hard_searches_12m": 0,
              "new_accounts_6m": 0}
    previous = None
    for search in sorted(searches, key=lambda s: _to_date(s["date"])):
        searched = _to_date(search["date"])
        if searched > today:
            raise ValueError("search dated in the future")
        kind = search.get("kind")
        if kind == "soft":
            continue
        if kind != "hard":
            raise ValueError(f"unknown search kind: {kind}")
        months = _months_between(searched, today)
        if months > 12:
            continue
        if previous is not None and (searched - previous).days <= 14:
            continue
        previous = searched
        result["hard_searches_12m"] += 1
        if months <= 6:
            result["hard_searches_6m"] += 1
    for account in accounts:
        if account.get("opened") is None:
            continue
        if 0 <= _months_between(_to_date(account["opened"]), today) <= 6:
            result["new_accounts_6m"] += 1
    return result

CARD_TYPES = ("credit_card", "store_card")
DATA_ERRORS = (ValueError, KeyError, TypeError, AttributeError, DecimalException)


def build_metrics_profile(applicant: CreditApplicant, today: date) -> dict:
    """US-M2-09: Build one profile with every Module 2 metric."""
    if applicant is None:
        raise ValueError("applicant is required")
    issues = []
    profile = {"dti": None, "overall_utilisation": None,
               "card_utilisation": None, "credit_history_age": None,
               "recent_activity": None, "payment_history": None,
               "delinquency": None, "negative_records": None}

    if applicant.monthly_income is None:
        issues.append("income missing")
    else:
        try:
            profile["dti"] = calculate_dti(
                applicant.monthly_income, applicant.income_type,
                applicant.housing_payment, applicant.loan_payments,
                applicant.card_balance, applicant.card_min_payment)
        except DATA_ERRORS as error:
            issues.append(f"income: {error}")

    accounts = applicant.accounts
    if not accounts:
        issues.append("accounts missing")
    else:
        try:
            overall = calculate_overall_utilisation(accounts)
            check_account_details(accounts, _to_date(today), getattr(applicant, "credit_limit", None))
            cards = [a for a in accounts if a.get("type") in CARD_TYPES]
            account_metrics = {
                "overall_utilisation": overall,
                "card_utilisation": analyse_card_utilisation(cards),
                "credit_history_age": calculate_credit_history_age(accounts,
                                                                   today)}
            profile.update(account_metrics)
            if profile["overall_utilisation"]["utilisation"] is None:
                issues.append("accounts: no usable revolving credit for utilisation")
        except DATA_ERRORS as error:
            issues.append(f"accounts: {error}")
        try:
            profile["recent_activity"] = calculate_recent_credit_activity(
                applicant.searches or [], accounts, today)
        except DATA_ERRORS as error:
            issues.append(f"searches: {error}")

    records = applicant.payment_records
    if not records:
        issues.append("payment records missing")
    else:
        try:
            payment_metrics = {
                "payment_history": evaluate_payment_history(records),
                "delinquency": detect_delinquency_patterns(records)}
            profile.update(payment_metrics)
            if profile["payment_history"]["consistency_score"] is None:
                issues.append("payment records: no payments due in the scoring period")
        except DATA_ERRORS as error:
            issues.append(f"payment records: {error}")

    try:
        profile["negative_records"] = assess_negative_records(
            applicant.public_records, today)
    except DATA_ERRORS as error:
        issues.append(f"public records: {error}")

    history = profile["credit_history_age"]
    profile["thin_file"] = history is None or history["thin_file"]
    if not issues:
        profile["completeness"] = "COMPLETE"
    elif len(issues) <= 2:
        profile["completeness"] = "PARTIAL"
    else:
        profile["completeness"] = "INSUFFICIENT"
    profile["data_issues"] = issues

    return profile
