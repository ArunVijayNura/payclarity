"""Discovery analysis: why payments fail, what users do next, and what it costs."""

from __future__ import annotations

import pandas as pd

from .data import REASON_LABEL


def failure_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    """Share of failures by reason, with who can fix them and how often users give up."""
    f = df[df["failed"]]
    out = f.groupby("reason").agg(
        failures=("failed", "size"),
        fault=("fault", "first"),
        retry_rate=("retried_same_bank", lambda s: (s | f.loc[s.index, "retried_other_bank"]).mean()),
        abandon_rate=("abandoned", "mean"),
        value_lost=("amount", lambda s: s[f.loc[s.index, "abandoned"]].sum()),
    )
    out["share_of_failures"] = out["failures"] / out["failures"].sum()
    out.index = out.index.map(REASON_LABEL)
    return out.sort_values("failures", ascending=False)


def headline(df: pd.DataFrame, users: pd.DataFrame) -> dict:
    """The numbers the case study quotes."""
    f = df[df["failed"]]
    pend = users["pending_debits"] > 0
    deg = df["bank_degraded"]
    same = f[f["retried_same_bank"] & f["bank_degraded"]]
    other = f[f["retried_other_bank"]]
    return {
        "attempts": len(df),
        "failure_rate": float(df["failed"].mean()),
        "technical_share": float((f["fault"] == "technical").mean()),
        "abandon_rate": float(f["abandoned"].mean()),
        "value_abandoned": float(f.loc[f["abandoned"], "amount"].sum()),
        "failure_rate_degraded": float(df.loc[deg, "failed"].mean()),
        "failure_rate_normal": float(df.loc[~deg, "failed"].mean()),
        "share_failures_in_outage": float(f["bank_degraded"].mean()),
        "same_bank_retry_success_outage": float(same["recovered"].mean()) if len(same) else float("nan"),
        "other_bank_retry_success": float(other["recovered"].mean()) if len(other) else float("nan"),
        "switch_rate_when_possible": float(
            f.loc[f["has_second_bank"] & f["fault"].eq("technical"), "retried_other_bank"].mean()),
        "inactive_after_pending": float(users.loc[pend, "inactive_next_month"].mean()),
        "inactive_no_pending": float(users.loc[~pend, "inactive_next_month"].mean()),
        "users_with_pending": float(pend.mean()),
        "inactive_rate": float(users["inactive_next_month"].mean()),
    }


def bank_health(df: pd.DataFrame, window_hours: int = 1, threshold: float = 0.30, min_attempts: int = 8) -> pd.DataFrame:
    """Per bank and hour: failure rate, and whether the bank should be flagged as degraded.

    This is the signal behind the "this bank is having trouble, pay from another account" nudge.
    """
    g = df.groupby(["bank", df["hour"] // window_hours])
    h = g.agg(attempts=("failed", "size"), failure_rate=("failed", "mean"), truly_degraded=("bank_degraded", "max"))
    h["flagged"] = (h["attempts"] >= min_attempts) & (h["failure_rate"] >= threshold)
    return h.reset_index().rename(columns={"hour": "window"})


def detector_quality(health: pd.DataFrame) -> dict:
    """How well the simple threshold catches real outages (precision / recall over bank-hours)."""
    tp = int((health["flagged"] & health["truly_degraded"]).sum())
    fp = int((health["flagged"] & ~health["truly_degraded"]).sum())
    fn = int((~health["flagged"] & health["truly_degraded"]).sum())
    return {"precision": tp / max(tp + fp, 1), "recall": tp / max(tp + fn, 1), "flagged_hours": tp + fp}
