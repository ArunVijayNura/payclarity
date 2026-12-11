# 6 · Experiment

← [Metrics](05-metrics.md) · Next: [Prototype →](07-prototype.md)

## Hypothesis

> If failed payments show **what happened, whether money is safe, and one next step**, then **fewer failed payments are abandoned** and **fewer users go inactive after a pending debit**, because users know what to do and trust that their money is safe.

## Design

- **Unit:** user (a user sees the same experience every time; no flip-flopping between messages)
- **Split:** 50/50, all three features on vs today's experience
- **Population:** illustrative test slice of **50,000** active users
- **Stratified by:** user's bank, so an outage at one bank hits both arms equally

## Sample size: the decision that shaped the design

Assumptions (from the synthetic month): **1.26 failures per user per month** → about **14,600 failures a week** in the test slice, **7,300 per arm**. 18% of users hit a pending debit each month → about **1,045 per arm per week**.

Failures from the same user aren't independent, so failure-level sample sizes are inflated by a **design effect of 1.3**.

| Metric | Baseline | Smallest change worth detecting | Needed per arm | With 1.3× | Time |
|---|:-:|:-:|:-:|:-:|:-:|
| **Abandonment after failure (primary)** | 70.2% | −5% relative | 2,751 | 3,577 | < 1 week |
| Abandonment after failure | 70.2% | −3% relative | 7,550 | 9,815 | 2 weeks |
| Inactive after pending debit (secondary) | 16.4% | −25% relative | 1,147 users | — | 2 weeks enrolment + 30-day follow-up |
| Inactive after pending debit | 16.4% | −20% relative | 1,835 users | — | 2 weeks enrolment + 30-day follow-up |

α = 0.05 two-sided, power = 0.80. Calculator: [experiment.py](../src/payclarity/experiment.py), also in the [prototype](https://payclarity.streamlit.app/).

**Decision:** run for **2 full weeks** even though the primary metric is powered in one, because payments follow a weekly and salary-day rhythm. That also powers a 3% effect. Read the primary metric at day 14 and the retention metric at day 44.

## Decision rules

| Result | Decision |
|---|---|
| Primary metric improves ≥ 5% and no guardrail breached | Ship to 100% |
| Primary improves, but a guardrail is breached | Fix the cause, re-test that feature only |
| Primary flat, secondary (retention) improves | Ship F3; re-think F1/F2 |
| No effect | Don't ship; go back to discovery on why users abandon |

## Threats to validity

- **Outages are lumpy.** One big outage can dominate a week. Stratifying by bank and running 2 weeks reduces this; we also report results with and without the largest outage.
- **Novelty.** New messages get more attention at first. Compare week 1 with week 2.
- **Sample ratio mismatch.** Check the 50/50 split daily; an imbalance means a bug in assignment.
- **Bundled features.** v1 tests all three together for speed. Per-feature effects come from the input metrics, plus a follow-up test if the bundle wins.
