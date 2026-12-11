"""Impact model for the three v1 features.

Every uplift here is a *planning assumption* the PM writes down before
building. The A/B test (docs/06-experiment.md) exists to replace them.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class Assumptions:
    # F1: plain-language failure message with one clear next step
    f1_extra_retry_user_fixable: float = 0.15  # extra share of user-fixable failures that get retried
    f1_retry_success_user_fixable: float = 0.70
    # F2: "Switch bank" nudge when the user's bank is degraded and they have a second account
    f2_switch_rate: float = 0.45  # share of eligible failures where the user takes the nudge
    f2_switch_success: float = 0.92
    f2_detector_recall: float = 0.856 # share of real outage hours the bank-health detector flags (measured)
    # F3: pending-debit tracker ("your money is safe, back by <date>")
    f3_inactive_reduction: float = 0.35  # relative cut in going inactive after a pending debit


def recovered_payments(df: pd.DataFrame, a: Assumptions = Assumptions()) -> pd.DataFrame:
    """Extra payments completed per month by F1 and F2, with their rupee value."""
    f = df[df["failed"] & df["abandoned"]]
    user_fix = f[f["fault"] == "user"]
    f1_n = len(user_fix) * a.f1_extra_retry_user_fixable * a.f1_retry_success_user_fixable
    f1_val = user_fix["amount"].mean() * f1_n if len(user_fix) else 0.0

    elig = f[f["bank_degraded"] & f["has_second_bank"]]
    f2_n = len(elig) * a.f2_detector_recall * a.f2_switch_rate * a.f2_switch_success
    f2_val = elig["amount"].mean() * f2_n if len(elig) else 0.0
    return pd.DataFrame([
        {"feature": "F1 Clear failure message + next step", "payments_recovered": round(f1_n), "value_inr": round(f1_val)},
        {"feature": "F2 Switch-bank nudge during outages", "payments_recovered": round(f2_n), "value_inr": round(f2_val)},
    ])


def retained_users(users: pd.DataFrame, a: Assumptions = Assumptions()) -> dict:
    """Users kept active by F3 among those who hit a pending debit."""
    pend = users[users["pending_debits"] > 0]
    lost_now = int(pend["inactive_next_month"].sum())
    saved = lost_now * a.f3_inactive_reduction
    return {"users_with_pending": len(pend), "inactive_now": lost_now, "users_retained": round(saved)}
