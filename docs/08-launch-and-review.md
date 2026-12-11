# 8 · Launch & review

← [Prototype](07-prototype.md) · [Home](../README.md)

## Rollout

| Stage | Who | Length | Move on when |
|---|---|---|---|
| Internal | Employees | 1 week | No crashes; every failure code maps to a reason |
| Experiment | 50,000 users, 50/50 | 2 weeks (+30-day follow-up for F3) | Decision rules in the [experiment plan](06-experiment.md#decision-rules) |
| Ramp | 10% → 50% | 2 weeks | Guardrails hold |
| Full | 100% | — | — |

**Kill switch:** each feature (F1, F2, F3) can be turned off on its own without an app release.

## Launch checklist

- [ ] Every UPI failure code mapped; unknown codes fall back to today's message and are logged
- [ ] Legal sign-off on all messages and refund dates
- [ ] Bank partnerships briefed on F2; weekly per-bank volume report set up
- [ ] Translations reviewed by native speakers
- [ ] Support agents can see the reason the user saw
- [ ] Dashboards: north star, inputs, guardrails, detector precision
- [ ] On-call runbook for the bank-health monitor

## Stakeholders

| Who | What they care about | How we keep them in |
|---|---|---|
| Payments engineering | Latency, reliability of the detector | Design review, shared dashboards |
| Bank partnerships | Relationships with partner banks | Review F2 wording before launch; weekly volume report |
| Legal / compliance | Correct refund promises | Sign-off on every message |
| Customer support | Fewer, clearer tickets | Preview of messages; reason shown in their tool |
| Leadership | Completed payments, retention | One-page weekly update |

## Post-launch review (illustrative mock)

> *This review is a **mock**. It shows the format, not real results.*

| | Goal | Result | |
|---|:-:|:-:|:-:|
| Abandonment after failure | −5% | −6.1% | ✅ |
| Inactive after pending debit | −25% | −19% | ⚠️ below goal, still significant |
| Wrong-PIN lockouts | ≤ +5% | +2% | ✅ |
| Support contacts per 1,000 failures | No increase | −11% | ✅ |
| Detector precision | ≥ 80% | 81% | ✅ (watch) |

**What we learned (mock):**
1. F2 worked best for heavy users with two accounts; most users have only one, so linking a second account (idea E) is now the top item.
2. F3's effect was smaller for users whose refund took more than 2 days. The date helps, but waiting still hurts.
3. Detector precision dropped at night when volume is low; the minimum-attempts rule needs to scale with time of day.

## Roadmap

| Now | Next | Later |
|---|---|---|
| Ship F1–F3 to 100% | Prompt to link a second bank (idea E) | Merchant view: "payment pending, you'll get it by…" |
| Time-of-day detector thresholds | Faster refunds with partner banks for timeouts | Extend to cards and wallets |
| | Per-feature A/B test to split the bundle | Share outage data with banks to prevent failures |
