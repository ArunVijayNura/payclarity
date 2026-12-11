"""Failure messages: what users see today vs what PayClarity shows.

Copy rules (from the PRD): say what happened in plain words, say whether the
money is safe, give exactly one next step, never blame the user for a
system problem.
"""

from __future__ import annotations

from dataclasses import dataclass

GENERIC_TODAY = "Payment failed. Please try again later."


@dataclass(frozen=True)
class Message:
    title: str
    body: str
    money_status: str
    primary_action: str


MESSAGES = {
    "bank_server_down": Message(
        "Your bank isn't responding right now",
        "This is a problem at your bank, not with your account. No money was taken.",
        "No money was debited",
        "Pay from your other bank account",
    ),
    "timeout_pending": Message(
        "Payment is taking longer than usual",
        "Your bank took the money but hasn't confirmed the payment yet. If it doesn't go through, "
        "it comes back automatically. We'll notify you either way.",
        "Money is safe: completes or returns by {refund_eta}",
        "Track this payment",
    ),
    "wrong_pin": Message(
        "That UPI PIN didn't match",
        "You have {pin_attempts_left} tries left today before your bank locks UPI for 24 hours.",
        "No money was debited",
        "Try again",
    ),
    "insufficient_balance": Message(
        "Not enough balance in this account",
        "Your bank declined the payment because the balance is lower than the amount.",
        "No money was debited",
        "Pay from another account",
    ),
    "daily_limit_exceeded": Message(
        "You've reached today's UPI limit for this account",
        "Banks cap how much you can send per day. The limit resets at midnight.",
        "No money was debited",
        "Pay from another account",
    ),
    "payee_bank_issue": Message(
        "The receiver's bank isn't responding",
        "This is a problem at their bank. No money was taken from you.",
        "No money was debited",
        "Retry in a few minutes (we'll remind you)",
    ),
}


def render(reason: str, has_second_bank: bool, refund_eta: str = "tomorrow, 6 PM", pin_attempts_left: int = 2) -> Message:
    """The message a user sees for a failure, adapted to their situation."""
    m = MESSAGES[reason]
    action = m.primary_action
    if action.startswith("Pay from") and not has_second_bank:
        action = "Retry in a few minutes (we'll remind you)" if reason == "bank_server_down" else "Add another bank account"
    return Message(
        m.title,
        m.body.format(refund_eta=refund_eta, pin_attempts_left=pin_attempts_left),
        m.money_status.format(refund_eta=refund_eta),
        action,
    )
