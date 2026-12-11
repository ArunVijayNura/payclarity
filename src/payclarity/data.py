"""Synthetic UPI payment attempts for one month.

Everything is generated. Rates are illustrative assumptions written below,
not figures from any real app, bank or network. They are set so that the
product question is realistic: most failures are not the user's fault, and
how the app handles a failure matters as much as the failure itself.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

BANKS = [f"Bank {c}" for c in "ABCDEFGH"]
SEGMENTS = ["new_to_upi", "regular", "heavy"]

# Failure reasons, who can fix them, and the share of failures each causes.
FAILURE_REASONS = {
    "bank_server_down": ("technical", 0.30),  # sender or receiver bank not responding
    "timeout_pending": ("technical", 0.14),  # money debited, status unknown; auto-reversal later
    "wrong_pin": ("user", 0.20),
    "insufficient_balance": ("user", 0.18),
    "daily_limit_exceeded": ("user", 0.08),
    "payee_bank_issue": ("technical", 0.10),
}

REASON_LABEL = {
    "bank_server_down": "Bank server down",
    "timeout_pending": "Timed out: money debited, status pending",
    "wrong_pin": "Wrong UPI PIN",
    "insufficient_balance": "Not enough balance",
    "daily_limit_exceeded": "Daily limit reached",
    "payee_bank_issue": "Receiver's bank issue",
    "none": "Succeeded",
}


def generate_attempts(n_users: int = 6000, seed: int = 11) -> pd.DataFrame:
    """One row per payment attempt over 30 days, with what the user did after a failure."""
    rng = np.random.default_rng(seed)
    seg = rng.choice(SEGMENTS, n_users, p=[0.25, 0.55, 0.20])
    attempts_per_user = rng.poisson(np.select([seg == "new_to_upi", seg == "regular"], [6, 14], 30)) + 1
    second_bank = rng.random(n_users) < np.select([seg == "new_to_upi", seg == "regular"], [0.15, 0.40], 0.60)
    user_bank = rng.choice(BANKS, n_users, p=[0.22, 0.18, 0.14, 0.12, 0.11, 0.09, 0.08, 0.06])

    # Bank outages: each bank has a few degraded hours in the month (by day*24 + hour).
    outage_hours = {b: set(rng.choice(30 * 24, size=rng.integers(6, 30), replace=False)) for b in BANKS}

    rows = []
    reasons = list(FAILURE_REASONS)
    base_mix = np.array([FAILURE_REASONS[r][1] for r in reasons])
    for u in range(n_users):
        for _ in range(attempts_per_user[u]):
            hour = int(rng.integers(0, 30 * 24))
            bank = user_bank[u]
            in_outage = hour in outage_hours[bank]
            p_fail = 0.55 if in_outage else (0.11 if seg[u] == "new_to_upi" else 0.06)
            failed = rng.random() < p_fail
            if not failed:
                reason = "none"
            elif in_outage:
                reason = rng.choice(["bank_server_down", "timeout_pending"], p=[0.75, 0.25])
            else:
                mix = base_mix.copy()
                if seg[u] == "new_to_upi":  # new users mistype PINs more
                    mix[reasons.index("wrong_pin")] *= 2.2
                reason = rng.choice(reasons, p=mix / mix.sum())
            amount = float(np.round(rng.lognormal(6.0 if rng.random() < 0.7 else 7.5, 0.9), 0))  # rupees

            # What happened next (only for failures)
            retried_same = retried_other_bank = recovered = False
            abandoned = False
            if failed:
                p_retry = {"wrong_pin": 0.85, "insufficient_balance": 0.30, "daily_limit_exceeded": 0.10,
                           "timeout_pending": 0.35, "bank_server_down": 0.55, "payee_bank_issue": 0.45}[reason]
                if rng.random() < p_retry:
                    if reason in ("bank_server_down", "timeout_pending") and second_bank[u] and rng.random() < 0.15:
                        retried_other_bank = True  # few users think to switch today
                        recovered = rng.random() < 0.92
                    else:
                        retried_same = True
                        p_ok = 0.25 if in_outage else {"wrong_pin": 0.80, "insufficient_balance": 0.55}.get(reason, 0.60)
                        recovered = rng.random() < p_ok
                abandoned = not recovered
            rows.append((u, seg[u], bank, second_bank[u], hour, in_outage, amount, failed, reason,
                         FAILURE_REASONS.get(reason, ("none",))[0], retried_same, retried_other_bank, recovered, abandoned))

    df = pd.DataFrame(rows, columns=["user_id", "segment", "bank", "has_second_bank", "hour", "bank_degraded",
                                     "amount", "failed", "reason", "fault", "retried_same_bank",
                                     "retried_other_bank", "recovered", "abandoned"])
    df["user_id"] = "u_" + df["user_id"].astype(str).str.zfill(5)
    return df


def user_outcomes(df: pd.DataFrame, seed: int = 11) -> pd.DataFrame:
    """Per user: what failures they saw this month, and whether they went inactive next month.

    Going inactive is driven mostly by *bad failure experiences* (pending debits, repeated
    failures, abandoned payments), plus background churn.
    """
    rng = np.random.default_rng(seed + 1)
    g = df.groupby("user_id")
    u = pd.DataFrame({
        "segment": g["segment"].first(),
        "attempts": g.size(),
        "failures": g["failed"].sum(),
        "pending_debits": g["reason"].apply(lambda s: int((s == "timeout_pending").sum())),
        "abandoned": g["abandoned"].sum(),
        "technical_failures": g["fault"].apply(lambda s: int((s == "technical").sum())),
    })
    z = (-3.0 + 0.85 * u["pending_debits"].clip(upper=3) + 0.35 * u["abandoned"].clip(upper=4)
         + 0.25 * (u["technical_failures"] >= 3) + np.where(u["segment"] == "new_to_upi", 0.6, 0.0)
         - 0.02 * u["attempts"].clip(upper=40) + rng.normal(0, 0.5, len(u)))
    u["inactive_next_month"] = (rng.random(len(u)) < 1 / (1 + np.exp(-z))).astype(int)
    return u.reset_index()
