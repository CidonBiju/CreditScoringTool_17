"""Inputs and expected officer messages for #17, independent of the implementation."""


def profile(events=0, severity=0):
    return {"payment_history": {"severe_events": events},
            "negative_records": {"max_severity": severity}}


PAYMENT = "Score capped at 599 due to a missed or defaulted payment."
RECORD = "Score capped at 599 due to a severe public record (severity {})."
