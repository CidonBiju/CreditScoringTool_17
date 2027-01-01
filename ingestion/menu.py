"""Module 1 - Data Ingestion & Storage: interactive CLI menu.

Owner: Ashvin. User story US-M1-09.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import date
from decimal import Decimal, InvalidOperation
from math import ulp
from pathlib import Path
from typing import Optional, Union

from ingestion.applicant_input import (
    check_card_total,
    create_applicant_profile,
    input_financial_data,
    validate_financial_data,
)
from ingestion.applicant_storage import (
    DEFAULT_DATA_FILE,
    load_applicant_records,
    parse_applicant_records,
    save_applicant_record,
    serialize_applicant,
)
from ingestion.credit_applicant import CreditApplicant, check_account_details


def _format_plain_value(value: object, empty_text: str = "none") -> str:
    """Render dicts, lists, tuples, or scalars as plain text without braces."""
    if value is None:
        return empty_text
    if isinstance(value, dict):
        if not value:
            return empty_text
        parts: list[str] = []
        for k, v in value.items():
            label = str(k).replace("_", " ")
            if isinstance(v, float):
                parts.append(f"{label}={v:.2f}")
            elif isinstance(v, (list, tuple)):
                inner = ", ".join(str(x) for x in v) if v else "none"
                parts.append(f"{label}=[{inner}]")
            else:
                parts.append(f"{label}={v}")
        return ", ".join(parts)
    if isinstance(value, (list, tuple)):
        return ", ".join(str(x) for x in value) if value else empty_text
    if isinstance(value, float):
        return f"{value:.2f}"
    return str(value)


def _pick_metric(metrics: dict, *keys: str) -> object:
    """Return the first present, non-None value from metrics for the given keys."""
    for key in keys:
        if key in metrics and metrics[key] is not None:
            return metrics[key]
    return None


def _load_existing_applicants(file_path: Union[str, Path]) -> list[CreditApplicant]:
    rows = load_applicant_records(file_path)
    applicants, skipped = parse_applicant_records(rows)
    for message in skipped:
        print(f"Warning: {message}")
    return applicants


def _find_applicant_by_id(
    file_path: Union[str, Path],
    prompt_text: str = "Enter applicant ID: ",
) -> Optional[CreditApplicant]:
    query = input(prompt_text).strip().upper()
    if not query:
        print("Applicant ID cannot be blank.")
        return None

    applicants = _load_existing_applicants(file_path)
    match = next(
        (app for app in applicants if app.applicant_id.strip().upper() == query),
        None,
    )
    if match is None:
        print(f"Applicant '{query}' not found.")
        return None
    return match


def _prompt_scoring_profile() -> str:
    """Prompt for scoring profile: Conservative (default/Standard) or High Risk."""
    raw = input(
        "Scoring profile [1=Conservative/Standard, 2=High Risk, Enter=Standard]: "
    ).strip().lower()
    if raw in ("", "1", "standard", "conservative"):
        return "Standard"
    if raw in ("2", "high risk", "high_risk", "highrisk"):
        return "High Risk"
    print(f"Unrecognised profile '{raw}'; defaulting to Standard.")
    return "Standard"


def _prompt_optional_float(prompt_text: str, current_value: float) -> float:
    raw = input(f"{prompt_text} (current {current_value:.2f}, Enter to keep): ").strip()
    if not raw:
        return float(current_value)
    try:
        return float(raw)
    except ValueError:
        print(f"Invalid number '{raw}'; keeping {current_value:.2f}.")
        return float(current_value)


def _map_accounts_to_model(raw_accounts: list[dict]) -> list[dict]:
    mapped: list[dict] = []
    for idx, acc in enumerate(raw_accounts, start=1):
        if not isinstance(acc, dict):
            continue
        closed_val = acc.get("closed")
        raw_status = acc.get("status")
        status = (
            raw_status.strip().lower()
            if isinstance(raw_status, str) and raw_status.strip()
            else ("closed" if closed_val else "open")
        )
        raw_type = acc.get("type")
        acc_type = (
            raw_type.strip().lower()
            if isinstance(raw_type, str) and raw_type.strip()
            else str(acc.get("name", "")).strip()
        )
        raw_id = acc.get("id")
        acc_id = (
            raw_id.strip()
            if isinstance(raw_id, str) and raw_id.strip()
            else f"ACC-{idx}"
        )
        mapped.append(
            {
                "id": acc_id,
                "name": acc.get("name", ""),
                "type": acc_type,
                "balance": acc.get("balance", acc.get("current_balance", 0.0)),
                "limit": acc.get("limit", acc.get("credit_limit", 0.0)),
                "status": status,
                "opened": acc.get("opened"),
                "closed": closed_val,
            }
        )
    return mapped


def _handle_add_applicant(file_path: Union[str, Path]) -> Optional[CreditApplicant]:
    existing_applicants = _load_existing_applicants(file_path)
    existing_ids = [
        app.applicant_id.strip().upper()
        for app in existing_applicants
        if isinstance(app.applicant_id, str) and app.applicant_id.strip()
    ]

    try:
        applicant = create_applicant_profile(existing_ids)
        financial_data = input_financial_data()
    except (ValueError, EOFError, KeyboardInterrupt) as exc:
        print(f"Applicant entry cancelled: {exc}")
        return None

    return _save_finances(applicant, financial_data, file_path)


def _handle_update_applicant(file_path: Union[str, Path]) -> None:
    """Append a corrected financial revision, preserving identity and history."""
    applicant = _handle_find_applicant(file_path)
    if applicant is None:
        return
    print("Re-enter all finances and accounts. Leave payment history empty to keep existing payments.")
    data = input_financial_data()
    if _save_finances(applicant, data, file_path, editing=True) is not None:
        print("Use option 4 to reassess and record the updated Conservative score.")


def _save_finances(applicant: CreditApplicant, financial_data: dict,
                   file_path: Union[str, Path], *, editing: bool = False) -> Optional[CreditApplicant]:
    errors = validate_financial_data(financial_data)
    if errors:
        print("Financial validation failed: " + "; ".join(errors))
        return None

    applicant.monthly_income = float(financial_data.get("monthly_income", 0.0))
    for field in ("monthly_expenses", "total_debt", "credit_limit"):
        value = financial_data.get(field)
        setattr(applicant, field, float(value) if value is not None else None)
    income_type_val = financial_data.get("income_type", "salaried")
    applicant.income_type = (
        income_type_val.strip().lower()
        if isinstance(income_type_val, str) and income_type_val.strip()
        else "salaried"
    )
    applicant.housing_payment = float(financial_data.get("housing_payment", 0.0))
    applicant.loan_payments = float(financial_data.get("loan_payments", 0.0))
    applicant.card_balance = float(
        financial_data.get("card_balance", financial_data.get("current_balance", 0.0))
    )
    applicant.card_min_payment = float(financial_data.get("card_min_payment", 0.0))
    if isinstance(financial_data.get("accounts"), list):
        applicant.accounts = _map_accounts_to_model(financial_data["accounts"])
    if financial_data.get("payment_records"):
        applicant.payment_records = [
            str(item).strip().upper() for item in financial_data["payment_records"]
        ]
    if editing:
        print(f"New details for {applicant.applicant_id}: income £{applicant.monthly_income:.2f}, "
              f"living expenses £{applicant.monthly_expenses:.2f}, {len(applicant.accounts)} accounts, "
              f"{len(applicant.payment_records)} payments.")
        if input("Save these changes? (yes/no): ").strip().lower() not in ("y", "yes"):
            print("Update cancelled.")
            return None
    else:
        applicant.public_records = list(financial_data.get("public_records") or [])
        applicant.searches = list(financial_data.get("searches") or [])

    try:
        serialized = serialize_applicant(applicant)
    except (TypeError, ValueError) as exc:
        print(f"Serialization failed: {exc}")
        return None

    if not save_applicant_record(serialized, file_path):
        print("Error: could not save applicant record.")
        return None

    if applicant.card_balance > 0 and not applicant.accounts:
        print("Warning: missing card details. Matching open cards are required before assessment.")
    action = "Updated" if editing else "Saved"
    print(f"{action} applicant {applicant.applicant_id}.")
    if not applicant.accounts or not applicant.payment_records:
        print("Use option 10 to complete missing accounts or payment history before assessment.")
    return applicant


def _handle_list_applicants(file_path: Union[str, Path]) -> list[CreditApplicant]:
    applicants = _load_existing_applicants(file_path)
    if not applicants:
        print("No saved applicants found.")
        return []

    for app in applicants:
        acc_count = len(app.accounts) if isinstance(app.accounts, list) else 0
        pay_count = len(app.payment_records) if isinstance(app.payment_records, list) else 0
        print(
            f"{app.applicant_id} | {app.name} | age={app.age} | "
            f"income=£{app.monthly_income:.2f} ({app.income_type}) | "
            f"card=£{app.card_balance:.2f} | accounts={acc_count} | payments={pay_count}"
        )
    return applicants


def _handle_find_applicant(file_path: Union[str, Path]) -> Optional[CreditApplicant]:
    query = input("Enter applicant ID: ").strip().upper()
    if not query:
        print("Applicant ID cannot be blank.")
        return None

    applicants = _load_existing_applicants(file_path)
    for app in applicants:
        if app.applicant_id.strip().upper() == query:
            accounts = app.accounts if isinstance(app.accounts, list) else []
            payments = app.payment_records if isinstance(app.payment_records, list) else []
            print(
                f"Found {app.applicant_id}: {app.name} "
                f"(age={app.age}, income_type={app.income_type}, "
                f"income=£{app.monthly_income:.2f}, housing=£{app.housing_payment:.2f}, "
                f"loans=£{app.loan_payments:.2f}, card_balance=£{app.card_balance:.2f}, "
                f"card_min=£{app.card_min_payment:.2f}, accounts={len(accounts)}, "
                f"payments={payments})"
            )
            for label, amount in (("Living expenses", app.monthly_expenses),
                                  ("Total outstanding debt", app.total_debt),
                                  ("Revolving credit limit", app.credit_limit)):
                print(label, "not recorded" if amount is None else f"£{amount:.2f}")
            for acc in accounts:
                if isinstance(acc, dict):
                    print(
                        f"  - {acc.get('id', 'ACC')}: {acc.get('type', 'account')} | "
                        f"name={acc.get('name', '')} | bal=£{acc.get('balance', 0)} | "
                        f"lim=£{acc.get('limit', 0)} | "
                        f"status={acc.get('status', 'unknown')} | "
                        f"opened={acc.get('opened')} | closed={acc.get('closed')}"
                    )
            return app

    print(f"Applicant '{query}' not found.")
    return None


def _prompt_optional_loan_request() -> dict:
    raw_amount = input("Requested loan amount (£, default 5000): ").strip()
    raw_term = input("Loan term in months (default 24): ").strip()

    if "_" in raw_amount or "_" in raw_term:
        raise ValueError("Use digits without underscores for amounts and terms.")
    try:
        entered = Decimal(raw_amount or "5000")
        if not entered.is_finite() or entered < Decimal("0.01") or entered != round(entered, 2):
            raise ValueError("Enter a positive loan amount in whole pennies.")
        amount = float(entered)
        # Downstream decisions use floats. Adjacent pennies must stay distinct.
        if Decimal(str(amount)) != entered or ulp(amount) > 0.01:
            raise ValueError("Loan amount cannot be represented accurately.")
    except InvalidOperation as exc:
        raise ValueError("Enter a valid loan amount.") from exc

    try:
        term_months = int(raw_term or "24")
    except ValueError as exc:
        raise ValueError("Enter a whole number of months.") from exc
    if term_months <= 0:
        raise ValueError("Loan term must be a positive integer in months.")

    return {
        "amount": amount,
        "term_months": term_months,
        "purpose": "personal_loan",
    }


def _record_monthly_score(applicant: CreditApplicant, score: int, today: date,
                          file_path: Union[str, Path]) -> None:
    """Append a revision only when the current month's final score changes."""
    from scoring.credit_scoring import format_score_history

    month = today.strftime("%Y-%m")
    entries = applicant.score_history
    try:
        # Use the chart's validation rules for dates, ordering and score bounds.
        format_score_history(entries)
    except ValueError:
        print("Warning: could not save score history because an entry is malformed.")
        return
    history = [{"month": month, "score": score}]
    history.extend(row for row in entries if row["month"] != month)
    if history == entries:
        return

    applicant.score_history = history
    if not save_applicant_record(serialize_applicant(applicant), file_path):
        applicant.score_history = entries
        print("Warning: could not save score history.")


def _handle_assess_applicant(file_path: Union[str, Path]) -> None:
    applicant = _find_applicant_by_id(file_path, "Enter applicant ID to assess: ")
    if applicant is None:
        return

    today = date.today()
    try:
        check_account_details(applicant.accounts, today, applicant.credit_limit)
        check_card_total(applicant.card_balance, applicant.accounts)
        if applicant.monthly_expenses is None:
            raise ValueError("Living expenses are missing or invalid.")
    except ValueError as exc:
        print(f"Financial validation failed: {exc} Use option 10 to update this record.")
        return

    try:
        loan_request = _prompt_optional_loan_request()
        profile_name = _prompt_scoring_profile()
    except ValueError as exc:
        print(f"Loan request validation errors: {exc}")
        return
    except (EOFError, KeyboardInterrupt):
        print("Assessment cancelled.")
        return

    from metrics.financial_metrics import build_metrics_profile, monthly_debt_payments
    from scoring.credit_scoring import (
        flag_score_caps,
        generate_score_summary,
        rank_score_factors,
        recalculate_score,
    )
    from decision.risk_decision import (
        assess_loan_request_suitability,
        assess_monthly_budget,
        calculate_max_loan_amount,
        calculate_monthly_repayment,
        classify_risk_category,
        generate_decision_summary,
        make_lending_decision,
        recommend_interest_rate,
        requires_manual_review,
        validate_application,
    )

    # 1. Module 2: Metrics profile
    try:
        metrics = build_metrics_profile(applicant, today)
    except Exception as exc:
        print(f"Metrics calculation failed: {exc}")
        return

    card_utilisation = _pick_metric(
        metrics,
        "card_utilisation",
        "card_utilization",
        "credit_card_utilisation",
        "credit_card_utilization",
    )
    credit_history_age = _pick_metric(
        metrics,
        "credit_history_age",
        "history_age",
        "account_age",
        "credit_age",
    )
    negative_records = _pick_metric(
        metrics,
        "negative_records",
        "public_records",
        "adverse_records",
    )
    recent_activity = _pick_metric(
        metrics,
        "recent_activity",
        "searches",
        "credit_searches",
        "recent_searches",
    )

    print(f"\n--- Metrics ({applicant.applicant_id} - {applicant.name}) ---")
    print(
        f"Completeness: {_format_plain_value(metrics.get('completeness'))} | "
        f"thin_file={_format_plain_value(metrics.get('thin_file'))}"
    )
    if metrics.get("data_issues"):
        print(f"Data issues: {_format_plain_value(metrics['data_issues'])}")
    print(f"DTI: {_format_plain_value(metrics.get('dti'))}")
    print(f"Overall utilisation: {_format_plain_value(metrics.get('overall_utilisation'))}")
    print(f"Card utilisation: {_format_plain_value(card_utilisation)}")
    print(f"Credit history age: {_format_plain_value(credit_history_age)}")
    print(f"Payment history: {_format_plain_value(metrics.get('payment_history'))}")
    print(f"Delinquency: {_format_plain_value(metrics.get('delinquency'))}")
    print(f"Negative records: {_format_plain_value(negative_records)}")
    print(f"Recent activity: {_format_plain_value(recent_activity)}")

    # 2. Module 3: Credit score
    try:
        score_result = recalculate_score(applicant, profile_name)
    except Exception as exc:
        print(f"Scoring failed: {exc}. Use option 10 to update this record.")
        return

    score = score_result["score"]
    breakdown = score_result.get("score_breakdown", {})
    cap_flags = score_result.get("cap_flags") or flag_score_caps(
        metrics, score_result.get("raw_score", score)
    )

    print("\n--- Credit Score ---")
    print(
        f"Score: {score} "
        f"(raw={_format_plain_value(score_result.get('raw_score'))}, "
        f"profile={_format_plain_value(score_result.get('profile'))})"
    )
    if cap_flags:
        print("Cap flags: " + "; ".join(_format_plain_value(f) for f in cap_flags))
    if breakdown:
        factors = rank_score_factors(breakdown)
        print(generate_score_summary(score, factors))

    # 3. Module 4: Risk category & lending decision
    try:
        risk_category = classify_risk_category(score, metrics)
    except Exception as exc:
        print(f"Risk classification failed: {exc}")
        return

    validation_errors = validate_application(score, loan_request)
    if validation_errors:
        print("Loan request validation errors: " + "; ".join(validation_errors))
        return
    manual_review = requires_manual_review(score, risk_category, metrics, loan_request)

    print("\n--- Risk & Decision ---")
    print(f"Risk category: {risk_category}")
    existing_commitments = monthly_debt_payments(
        applicant.housing_payment, applicant.loan_payments,
        applicant.card_balance, applicant.card_min_payment,
    )
    monthly_income = float(applicant.monthly_income or 0.0)
    dti_val = metrics.get("dti")

    if monthly_income > 0 and isinstance(dti_val, (int, float)):
        max_loan = calculate_max_loan_amount(risk_category, monthly_income, float(dti_val))
        rate = recommend_interest_rate(
            risk_category, loan_request["amount"], loan_request["term_months"]
        )
        monthly_repayment = calculate_monthly_repayment(
            loan_request["amount"], rate, loan_request["term_months"]
        )
        affordability = assess_monthly_budget(
            monthly_repayment, monthly_income, existing_commitments, applicant.monthly_expenses
        )
        suitability = assess_loan_request_suitability(
            loan_request["amount"], max_loan, affordability
        )
        decision = make_lending_decision(
            risk_category, affordability, suitability, manual_review
        )

        reasons = list(manual_review[1])
        if not reasons:
            reasons = [
                affordability["reason"],
                suitability["reason"],
            ]
        loan_terms = {
            "amount": min(loan_request["amount"], max_loan) if max_loan > 0 else loan_request["amount"],
            "interest_rate": rate,
            "term_months": loan_request["term_months"],
        }
        try:
            summary = generate_decision_summary(decision, loan_terms, reasons)
            if score_result["profile"] == "Conservative":
                _record_monthly_score(applicant, score, today, file_path)
            print(summary)
            if decision == "APPROVE":
                print(f"Monthly repayment: GBP {monthly_repayment:,.2f}")
        except ValueError:
            print(f"Decision: {decision}")
            print(f"Max loan: £{max_loan:.2f} | Indicative rate: {rate:.2f}%")
            print(f"Affordability: {_format_plain_value(affordability)}")
            print(f"Suitability: {_format_plain_value(suitability)}")
            print(f"Manual review: {_format_plain_value(manual_review)}")
    else:
        print("Decision skipped: missing valid monthly_income or DTI for affordability check.")


def _handle_simulate_card_payoff(file_path: Union[str, Path]) -> None:
    """Option 5: Simulate paying off an open credit card without saving changes."""
    applicant = _find_applicant_by_id(file_path, "Enter applicant ID to simulate payoff: ")
    if applicant is None:
        return

    card_id = input("Enter credit card account ID to pay off: ").strip()
    if not card_id:
        print("Card ID cannot be blank.")
        return

    from scoring.credit_scoring import simulate_card_payoff

    try:
        result = simulate_card_payoff(applicant, card_id)
    except ValueError as exc:
        print(f"Card payoff simulation failed: {exc}")
        return

    print("\n--- Card Payoff Simulation (Preview Only - Not Saved) ---")
    print(f"Card ID: {card_id}")
    print(f"Current score: {result['current_score']}")
    print(f"Simulated score: {result['simulated_score']}")
    print(f"Change: {result['change']:+d}")


def _handle_view_score_history(file_path: Union[str, Path]) -> None:
    """Option 6: Render a monthly credit score history chart."""
    applicant = _find_applicant_by_id(file_path, "Enter applicant ID for score history: ")
    if applicant is None:
        return

    raw_months = input("Months to display (1-12, default 12): ").strip()
    months = 12
    if raw_months:
        try:
            months = int(raw_months)
        except ValueError:
            print("Invalid month count; defaulting to 12.")
            months = 12

    history = getattr(applicant, "score_history", None)
    if not history:
        print("No score history recorded for this applicant.")
        return

    from scoring.credit_scoring import format_score_history

    try:
        chart = format_score_history(history, months=months)
    except ValueError as exc:
        print(f"Score history unavailable: {exc}")
        return

    print(f"\n--- Score History ({applicant.applicant_id}) ---")
    print(chart)


def _handle_score_drop_alert(file_path: Union[str, Path]) -> None:
    """Option 7: Check for a score drop over 20 points in the latest two months."""
    applicant = _find_applicant_by_id(file_path, "Enter applicant ID for drop alert check: ")
    if applicant is None:
        return

    history = getattr(applicant, "score_history", None)
    if not history:
        print("No score history recorded; no drop alert.")
        return

    from scoring.credit_scoring import check_score_drop_alert

    try:
        alert = check_score_drop_alert(history)
    except ValueError as exc:
        print(f"Score drop alert check failed: {exc}")
        return

    if alert:
        print(f"ALERT: {alert}")
    else:
        print("No significant score drop alert.")


def _handle_peer_comparison(file_path: Union[str, Path]) -> None:
    """Option 8: Compare applicant's score against peers in the same age bracket."""
    applicants = _load_existing_applicants(file_path)
    if not applicants:
        print("No saved applicants found.")
        return

    query = input("Enter applicant ID for peer comparison: ").strip().upper()
    if not query:
        print("Applicant ID cannot be blank.")
        return

    applicant = next(
        (app for app in applicants if app.applicant_id.strip().upper() == query),
        None,
    )
    if applicant is None:
        print(f"Applicant '{query}' not found.")
        return

    history = getattr(applicant, "score_history", None)
    latest_score: Optional[int] = None
    if isinstance(history, list) and history and isinstance(history[0], dict):
        candidate = history[0].get("score")
        if type(candidate) is int:
            latest_score = candidate

    if latest_score is None:
        from scoring.credit_scoring import recalculate_score

        try:
            latest_score = recalculate_score(applicant, "Standard")["score"]
        except Exception as exc:
            print(f"Could not determine current score for comparison: {exc}")
            return

    from scoring.credit_scoring import compare_with_age_bracket

    try:
        comparison = compare_with_age_bracket(latest_score, applicant.age, applicants)
    except ValueError as exc:
        print(f"Peer comparison failed: {exc}")
        return

    print(f"\n--- Peer Comparison ({applicant.applicant_id}) ---")
    print(f"Score compared: {latest_score}")
    print(f"Age bracket: {comparison['age_bracket']}")
    print(f"Bracket average: {comparison['bracket_average']:.2f}")
    print(f"Difference vs bracket: {comparison['difference']:+.2f}")


def _handle_recalculate_after_update(file_path: Union[str, Path]) -> None:
    """Option 9: Preview recalculated score after updating financial fields (in-memory only)."""
    applicant = _find_applicant_by_id(file_path, "Enter applicant ID to recalculate: ")
    if applicant is None:
        return

    updated = deepcopy(applicant)
    updated.monthly_income = _prompt_optional_float(
        "Monthly income (£)", float(updated.monthly_income or 0.0)
    )
    updated.housing_payment = _prompt_optional_float(
        "Housing payment (£)", float(updated.housing_payment or 0.0)
    )
    updated.loan_payments = _prompt_optional_float(
        "Loan payments (£)", float(updated.loan_payments or 0.0)
    )
    updated.card_balance = _prompt_optional_float(
        "Card balance (£)", float(updated.card_balance or 0.0)
    )
    updated.card_min_payment = _prompt_optional_float(
        "Card min payment (£)", float(updated.card_min_payment or 0.0)
    )
    profile_name = _prompt_scoring_profile()

    from scoring.credit_scoring import recalculate_score

    try:
        # DTI uses the aggregate balance, but utilisation uses individual cards.
        if updated.card_balance != applicant.card_balance:
            cards = [account for account in updated.accounts
                     if account.get("type") == "credit_card" and account.get("status") == "open"]
            if len(cards) > 1 and updated.card_balance != 0:
                raise ValueError("Cannot split a new balance across multiple open cards. "
                                 "Use option 5 to preview a specific payoff.")
            for card in cards:
                card["balance"] = updated.card_balance
            if updated.card_balance == 0:
                updated.card_min_payment = 0.0
        check_account_details(updated.accounts, date.today(), updated.credit_limit)
        check_card_total(updated.card_balance, updated.accounts)
        result = recalculate_score(updated, profile_name)
    except Exception as exc:
        print(f"Recalculation failed: {exc}")
        return

    print("\n--- Recalculated Score Preview (Not Saved to File) ---")
    print(f"Profile: {result.get('profile', profile_name)}")
    print(f"Final score: {result['score']} (raw={_format_plain_value(result.get('raw_score'))})")
    cap_flags = result.get("cap_flags") or []
    if cap_flags:
        print("Cap flags: " + "; ".join(_format_plain_value(flag) for flag in cap_flags))
    breakdown = result.get("score_breakdown")
    if breakdown:
        print(f"Breakdown: {_format_plain_value(breakdown)}")


def run_ingestion_menu(
    file_path: Union[str, Path] = DEFAULT_DATA_FILE,
    max_invalid_choices: int = 10,
) -> None:
    """US-M1-09: Run the interactive Module 1 CLI menu loop."""
    handlers = {
        "1": _handle_add_applicant,
        "2": _handle_list_applicants,
        "3": _handle_find_applicant,
        "4": _handle_assess_applicant,
        "5": _handle_simulate_card_payoff,
        "6": _handle_view_score_history,
        "7": _handle_score_drop_alert,
        "8": _handle_peer_comparison,
        "9": _handle_recalculate_after_update,
        "10": _handle_update_applicant,
    }
    invalid_choices = 0

    while True:
        print("\n=== Module 1: Applicant Ingestion Menu ===")
        print("1. Add applicant")
        print("2. List applicants")
        print("3. Find applicant by ID")
        print("4. Assess applicant")
        print("5. Simulate credit card payoff")
        print("6. View score history")
        print("7. Check score drop alerts")
        print("8. Compare with age bracket")
        print("9. Recalculate score after financial update (preview only)")
        print("10. Update financial details and accounts (save changes)")
        print("0. Exit")

        try:
            choice = input("Select an option: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting menu.")
            break

        if choice in ("0", "q", "quit", "exit"):
            print("Goodbye.")
            break
        handler = handlers.get(choice)
        if handler is None:
            invalid_choices += 1
            print(f"Invalid option '{choice}'.")
            if invalid_choices >= max_invalid_choices:
                print("Too many invalid choices; returning.")
                break
            continue

        invalid_choices = 0
        try:
            handler(file_path)
        except (EOFError, KeyboardInterrupt):
            print("Operation cancelled.")
        except ValueError as exc:
            print(f"Operation cancelled: {exc}")


def run_main_menu(
    file_path: Union[str, Path] = DEFAULT_DATA_FILE,
    max_invalid_choices: int = 10,
) -> None:
    """Entry-point alias expected by main.py."""
    run_ingestion_menu(file_path=file_path, max_invalid_choices=max_invalid_choices)
