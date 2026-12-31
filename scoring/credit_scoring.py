"""Module 3 - Scoring Algorithm.

Owner: Gokul. User stories US-M3-01 to US-M3-09.

Uses the Module 2 metrics profile to produce and explain the final
credit score (300 to 850).
"""

from bisect import bisect_right
from copy import deepcopy
from datetime import date
from decimal import Decimal
from math import isfinite
from operator import itemgetter
from re import fullmatch

from ingestion.credit_applicant import CreditApplicant
from metrics.financial_metrics import build_metrics_profile


def rank_score_factors(score_breakdown: dict) -> dict:
    """US-M3-01: Return up to three positive and three negative score factors.

    Each non-blank factor name maps to signed points (an int or finite float).
    The top_positive and top_negative lists contain (name, points) pairs,
    strongest first. Equal points retain input order. Zero has no impact.
    Raises ValueError for a malformed breakdown.
    """
    if not isinstance(score_breakdown, dict):
        raise ValueError("score_breakdown must be a dictionary")

    positive = []
    negative = []
    for name, points in score_breakdown.items():
        if not isinstance(name, str) or not name.strip():
            raise ValueError("factor names must be non-blank strings")
        if type(points) not in (int, float):
            raise ValueError("factor points must be numeric")
        if isinstance(points, float) and not isfinite(points):
            raise ValueError("factor points must be finite")
        if points > 0:
            positive.append((name, points))
        elif points < 0:
            negative.append((name, points))

    positive.sort(key=itemgetter(1), reverse=True)
    negative.sort(key=itemgetter(1))
    return {"top_positive": positive[:3], "top_negative": negative[:3]}


def simulate_card_payoff(applicant: CreditApplicant, card_id: str) -> dict:
    """US-M3-02: Estimate the effect of paying off one open credit card.

    Match a unique ID ignoring case and surrounding spaces. Keep the limit
    open and scale the reported monthly minimum by the debt left unpaid.
    The reported debt must match the open credit cards to the penny.
    Both scores use the default profile and caps. No records are saved.

    Return integer current_score, simulated_score and signed change.
    Raise ValueError for invalid requests or insufficient scoring data.
    """
    if not isinstance(applicant, CreditApplicant) or not isinstance(applicant.accounts, list):
        raise ValueError("Expected an applicant with a list of accounts")
    if not isinstance(card_id, str) or not card_id.strip():
        raise ValueError("A non-blank card ID is required")

    wanted = card_id.strip().casefold()
    matches = []
    for index, account in enumerate(applicant.accounts):
        if not isinstance(account, dict) or not isinstance(account.get("id"), str):
            raise ValueError("Each account needs a text ID")
        if account["id"].strip().casefold() == wanted:
            matches.append(index)
    if len(matches) != 1:
        raise ValueError("Card ID must identify exactly one account")
    selected = matches[0]
    card = applicant.accounts[selected]
    if card.get("type") != "credit_card" or card.get("status") != "open":
        raise ValueError("Select an open credit card")

    balance, limit = card.get("balance"), card.get("limit")
    total, minimum = applicant.card_balance, applicant.card_min_payment
    balances = [item.get("balance") for item in applicant.accounts
                if item.get("type") == "credit_card" and item.get("status") == "open"]
    for amount in (limit, total, minimum, *balances):
        if type(amount) not in (int, float) or not isfinite(amount) or amount < 0:
            raise ValueError("Card amounts must be finite non-negative numbers")
    if limit == 0:
        raise ValueError("Check the credit limit")

    # Compare monetary amounts at penny precision, including totals such as 0.1 + 0.2.
    reported = round(Decimal(str(total)), 2)
    combined = sum(Decimal(str(value)) for value in balances)
    if reported != round(combined, 2):
        raise ValueError("The total card balance must match the open credit cards")

    current = recalculate_score(applicant)["score"]
    simulated = current
    payoff = round(Decimal(str(balance)), 2)
    if payoff > 0:
        projected = deepcopy(applicant)
        projected.accounts[selected]["balance"] = 0
        # The file stores a single minimum across cards. Estimate it to the penny.
        remaining = reported - payoff
        projected.card_balance = float(remaining)
        projected.card_min_payment = float(round(Decimal(str(minimum)) * remaining / reported, 2))
        simulated = recalculate_score(projected)["score"]
    return {"current_score": current, "simulated_score": simulated, "change": simulated - current}


def format_score_history(score_history: list, months: int = 12) -> str:
    """US-M3-03: Return a monthly text chart ending in the current month.

    Accept 1 to 12 months and a newest-first list of unique YYYY-MM entries
    with integer scores from 300 to 850. Reject malformed or future records
    with ValueError. Show gaps explicitly and preserve the input order.
    """
    if type(months) is not int or not 1 <= months <= 12:
        raise ValueError("months must be an integer from 1 to 12")
    if not isinstance(score_history, list):
        raise ValueError("score_history must be a list")

    # Zero-based month numbers keep December and January one step apart.
    today = date.today()
    current = today.year * 12 + today.month - 1
    first = current - months + 1
    previous = current + 1
    scores = {}
    for entry in score_history:
        if not isinstance(entry, dict):
            raise ValueError("Each history entry must be a dictionary")
        month = entry.get("month")
        score = entry.get("score")
        if not isinstance(month, str) or not fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", month):
            raise ValueError("Expected a month in YYYY-MM format")
        year = int(month[:4])
        if year == 0:
            raise ValueError("Year must be positive")
        index = year * 12 + int(month[5:]) - 1
        if index > current:
            raise ValueError("History cannot contain a future month")
        if index >= previous:
            raise ValueError("Months must be unique and newest first")
        if type(score) is not int or not 300 <= score <= 850:
            raise ValueError("score must be an integer from 300 to 850")
        previous = index
        if index >= first:
            scores[index] = score

    if not scores:
        return "No scores in this period."

    rows = ["Credit score history (each # = 10 points above 300)"]
    for index in range(first, current + 1):
        year, month_offset = divmod(index, 12)
        label = f"{year:04d}-{month_offset + 1:02d}"
        if index in scores:
            score = scores[index]
            bar = "#" * ((score - 300) // 10)
            rows.append(f"{label} | {score} | {bar}".rstrip())
        else:
            rows.append(f"{label} | No score")
    return "\n".join(rows)


def apply_weighting_profile(metrics_profile: dict,
                            profile_name: str) -> dict:
    """US-M3-04: Score the applicant using a chosen weighting profile.

    Args:
        metrics_profile: The profile from build_metrics_profile().
        profile_name: e.g. "Conservative" or "High Risk".

    Returns:
        {"score": int, "score_breakdown": dict, "profile": str}
    """
    weights_by_profile = {
        "Conservative": {"payment_history": 0.40, "dti": 0.35, "utilisation": 0.25},
        "High Risk": {"payment_history": 0.60, "dti": 0.25, "utilisation": 0.15},
    }
    if not isinstance(profile_name, str) or profile_name not in weights_by_profile:
        raise ValueError(f"Unknown weighting profile: {profile_name}")

    if not isinstance(metrics_profile, dict):
        raise ValueError("metrics_profile must be a dictionary")
    payments = metrics_profile.get("payment_history")
    if not isinstance(payments, dict) or payments.get("consistency_score") is None:
        raise ValueError("Insufficient payment history")

    payment_score = payments["consistency_score"]
    dti = metrics_profile.get("dti")
    usage = metrics_profile.get("overall_utilisation")
    utilisation = usage.get("utilisation") if isinstance(usage, dict) else None
    raw_metrics = {
        "payment_history": payment_score,
        "dti": dti,
        "utilisation": utilisation,
    }
    for name, value in raw_metrics.items():
        if type(value) not in (int, float) or not 0 <= value <= 100:
            raise ValueError(f"{name} must be a number between 0 and 100")

    # Keep decimal inputs exact through the final round, including half-point ties.
    factor_scores = {
        "payment_history": Decimal(str(payment_score)),
        "dti": 100 - Decimal(str(dti)),
        "utilisation": 100 - Decimal(str(utilisation)),
    }
    weights = weights_by_profile[profile_name]
    contributions = {
        name: (value - 50) * Decimal(str(weights[name])) * Decimal("5.5")
        for name, value in factor_scores.items()
    }
    return {
        "score": round(575 + sum(contributions.values())),
        "score_breakdown": {name: float(points) for name, points in contributions.items()},
        "profile": profile_name,
    }


def check_score_drop_alert(score_history: list) -> str:
    """US-M3-05: Warn about a drop over 20 points in the latest monthly pair.

    Inspect at most two newest-first records. Invalid records raise ValueError.
    Return an empty string for insufficient data, a gap or no qualifying drop.
    """
    if not isinstance(score_history, list):
        raise ValueError("score_history must be a list")

    today = date.today()
    current = today.year * 12 + today.month - 1
    indices = []
    for entry in score_history[:2]:
        if not isinstance(entry, dict):
            raise ValueError("Each history entry must be a dictionary")
        month = entry.get("month")
        score = entry.get("score")
        if not isinstance(month, str) or not fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", month):
            raise ValueError("Expected a month in YYYY-MM format")
        year = int(month[:4])
        if year == 0:
            raise ValueError("Year must be positive")
        index = year * 12 + int(month[5:]) - 1
        if index > current:
            raise ValueError("History cannot contain a future month")
        if type(score) is not int or not 300 <= score <= 850:
            raise ValueError("score must be an integer from 300 to 850")
        indices.append(index)

    if len(indices) < 2:
        return ""
    # December and January have consecutive indices even across a year boundary.
    interval = indices[0] - indices[1]
    if interval <= 0:
        raise ValueError("Months must be unique and newest first")
    if interval > 1:
        return ""

    latest, previous = score_history[:2]
    drop = previous["score"] - latest["score"]
    if drop <= 20:
        return ""
    return (
        f"Your credit score dropped by {drop} points from {previous['score']} "
        f"({previous['month']}) to {latest['score']} ({latest['month']}). "
        "Check your credit report for errors or unfamiliar activity."
    )


def compare_with_age_bracket(score: int, age: int,
                             all_applicants: list) -> dict:
    """US-M3-06: Compare a score with the mean of its supplied age group.

    Use one newest score per applicant, including the subject if supplied.
    Ignore other age bands and empty histories. Raise ValueError for bad
    input, duplicate scored IDs in the band or no usable scores.

    Return age_bracket (str), bracket_average and difference (floats).
    Difference is the target minus the mean rounded to two decimal places.
    """
    if type(score) is not int or not 300 <= score <= 850:
        raise ValueError("score must be an integer from 300 to 850")
    if type(age) is not int or not 18 <= age <= 120:
        raise ValueError("age must be an integer from 18 to 120")
    if not isinstance(all_applicants, list):
        raise ValueError("all_applicants must be a list")

    # Each cut-off starts a new band. The final band includes age 120.
    cutoffs = (25, 35, 45, 55, 65)
    band = bisect_right(cutoffs, age)
    label = ("18-24", "25-34", "35-44", "45-54", "55-64", "65+")[band]
    scores = {}
    for applicant in all_applicants:
        if not isinstance(applicant, CreditApplicant):
            raise ValueError("Expected a CreditApplicant")
        if type(applicant.age) is not int or not 18 <= applicant.age <= 120:
            raise ValueError("Invalid applicant age")
        if bisect_right(cutoffs, applicant.age) != band:
            continue

        history = applicant.score_history
        if not isinstance(history, list):
            raise ValueError("score_history must be a list")
        if not history:
            continue
        latest = history[0]
        if not isinstance(latest, dict):
            raise ValueError("Latest score entry must be a dictionary")
        points = latest.get("score")
        if type(points) is not int or not 300 <= points <= 850:
            raise ValueError("Invalid latest score")

        key = applicant.applicant_id
        if not isinstance(key, str) or not key.strip():
            raise ValueError("Missing applicant ID")
        key = key.strip().upper()
        if key in scores:
            raise ValueError("Duplicate applicant ID in age bracket")
        scores[key] = points

    if not scores:
        raise ValueError("No scores available for this age bracket")
    average = round(Decimal(sum(scores.values())) / len(scores), 2)
    return {"age_bracket": label, "bracket_average": float(average),
            "difference": float(score - average)}


# The coursework risk model treats scores below 600 as high risk.
SEVERE_SCORE_CAP = 599


def flag_score_caps(metrics_profile: dict, score: int) -> list[str]:
    """US-M3-07: Explain a cap on a pre-cap score from 300 to 850.

    Return one message per applicable cause, payment first. The caller
    uses SEVERE_SCORE_CAP when the list is non-empty. Neither the profile
    nor the original score is changed. Invalid or missing inputs raise ValueError.
    """
    if type(score) is not int or not 300 <= score <= 850:
        raise ValueError("score must be an integer from 300 to 850")
    if not isinstance(metrics_profile, dict):
        raise ValueError("metrics_profile must be a dictionary")

    payments = metrics_profile.get("payment_history")
    if not isinstance(payments, dict):
        raise ValueError("Missing or invalid payment_history")
    events = payments.get("severe_events")
    if type(events) is not int or events < 0:
        raise ValueError("severe_events must be a non-negative integer")

    records = metrics_profile.get("negative_records")
    if not isinstance(records, dict):
        raise ValueError("Missing or invalid negative_records")
    severity = records.get("max_severity")
    if type(severity) is not int or not 0 <= severity <= 4:
        raise ValueError("max_severity must be an integer from 0 to 4")

    if score <= SEVERE_SCORE_CAP:
        return []

    flags = []
    if events > 0:
        flags.append(f"Score capped at {SEVERE_SCORE_CAP} due to a missed or defaulted payment.")
    if severity >= 3:
        flags.append(f"Score capped at {SEVERE_SCORE_CAP} due to a severe public record (severity {severity}).")
    return flags


def recalculate_score(applicant: CreditApplicant,
                      profile_name: str = "Standard") -> dict:
    """US-M3-08: Rebuild today's score from the current applicant, without saving it.

    Standard selects Conservative. The profile and signed score_breakdown
    describe raw_score. The final score includes any cap explained by cap_flags.
    Invalid requests and missing scoring inputs raise ValueError.
    """
    if not isinstance(applicant, CreditApplicant):
        raise ValueError("Expected a CreditApplicant")
    if profile_name == "Standard":
        profile_name = "Conservative"
    elif profile_name not in ("Conservative", "High Risk"):
        raise ValueError("Unknown weighting profile")

    # A partial metrics report is useful to the menu, but a malformed account
    # container cannot be a scoring input.
    if not isinstance(applicant.accounts, list) or any(
            not isinstance(account, dict) for account in applicant.accounts):
        raise ValueError("Malformed applicant data")

    try:
        metrics = build_metrics_profile(applicant, date.today())
    except (AttributeError, TypeError, OverflowError) as error:
        raise ValueError("Malformed applicant data") from error

    # A partial profile can still be scored if only unrelated metrics are missing.
    if metrics["dti"] is None:
        raise ValueError("Cannot calculate debt-to-income ratio")
    payments = metrics["payment_history"]
    if payments is None or payments["consistency_score"] is None:
        raise ValueError("Insufficient payment history")
    usage = metrics["overall_utilisation"]
    if usage is None or usage["utilisation"] is None:
        raise ValueError("Cannot calculate credit utilisation")

    result = apply_weighting_profile(metrics, profile_name)
    result["raw_score"] = result["score"]
    result["cap_flags"] = flag_score_caps(metrics, result["raw_score"])
    if result["cap_flags"]:
        result["score"] = SEVERE_SCORE_CAP
    return result


def generate_score_summary(score: int, factors: dict) -> str:
    """US-M3-09: Explain the final score using the output of rank_score_factors.

    Keep the supplied order within each group. The ranked list can omit
    smaller factors, so its contributions cannot reconstruct the final score.
    Reject invalid scores and malformed or incorrectly signed entries.
    """
    if type(score) is not int or not 300 <= score <= 850:
        raise ValueError("score must be an integer between 300 and 850")
    if not isinstance(factors, dict):
        raise ValueError("factors must be a dictionary")

    labels = {
        "payment history": "Your payment history",
        "": "Another factor",
        "dti": "Your debt relative to your income",
        "utilisation": "The share of your credit limit you used",
    }
    sentences = [f"Your credit score is {score}."]
    for group, verb in (("top_positive", "raised"), ("top_negative", "lowered")):
        entries = factors.get(group)
        if not isinstance(entries, list) or len(entries) > 3:
            raise ValueError(f"{group} must be a list of up to three factors")

        for entry in entries:
            if not isinstance(entry, tuple) or len(entry) != 2:
                raise ValueError("Each factor must be a (name, points) pair")
            name, points = entry
            if not isinstance(name, str) or not name.strip():
                raise ValueError("Factor names must be non-blank strings")
            if type(points) not in (int, float) or (
                isinstance(points, float) and not isfinite(points)
            ):
                raise ValueError("Points must be finite numbers")
            if points == 0 or (points > 0) != (group == "top_positive"):
                raise ValueError(f"Incorrect sign for {group}")

            label = " ".join(name.replace("_", " ").split())
            subject = labels.get(label, f"Your {label}")
            amount = abs(points)
            if amount < 0.01:
                change = "less than 0.01 points"
            else:
                # Use decimal ties-to-even for the displayed points as well as the score.
                number = format(Decimal(str(amount)), ".2f").removesuffix(".00")
                unit = "point" if number == "1" else "points"
                change = f"{number} {unit}"
            sentences.append(f"{subject} {verb} your score by {change}.")

    if len(sentences) == 1:
        sentences.append("No factors raised or lowered your score.")
    return " ".join(sentences)
