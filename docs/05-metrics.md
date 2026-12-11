# 5 · Metrics

← [PRD](04-prd.md) · Next: [Experiment →](06-experiment.md)

## North star: payment intents completed

> **Share of payment intents that end in a successful payment, including after a retry.**

Today: **94.5%** (5,316 of 96,059 intents abandoned in the synthetic month).

**Why this and not "failure rate"?** Failure rate is mostly decided by banks. Intent completion measures what *we* control: whether a user who wanted to pay ends up paying. It also rewards fixing a failure, not hiding it.

## Metric tree

```mermaid
graph TD
    NS["⭐ Payment intents completed<br/>94.5%"] --> A["Failure rate<br/>7.9% (mostly banks)"]
    NS --> B["Recovery after a failure<br/>29.8% recovered"]
    B --> B1["F1: retries on user-fixable failures"]
    B --> B2["F2: switches to another bank during outages<br/>7% today"]
    NS -.long term.-> R["Users still active next month"]
    R --> R1["F3: inactive after a pending debit<br/>16.4% today"]
```

## Input metrics (one per feature)

| Feature | Metric | Today |
|---|---|:-:|
| F1 | Abandonment of user-fixable failures | 62% |
| F2 | Share of eligible outage failures where the user switched bank | 7% |
| F2 | Bank-health detector recall / precision | 86% / 84% (prototype) |
| F3 | Users inactive next month after a pending debit | 16.4% |

## Guardrails

The test fails if any of these get worse beyond the limit, even if the north star improves.

| Guardrail | Why it could get worse | Limit |
|---|---|---|
| Wrong-PIN lockouts per 1,000 users | F1 encourages retries | ≤ +5% |
| Support contacts per 1,000 failures | Clearer messages might prompt complaints | No increase |
| Time from "Pay" to result (p95) | Extra checks before the message | ≤ +100 ms |
| Detector precision | False flags teach users to ignore F2 | ≥ 80% |
| Double payments per 1,000 pending debits | Users pay again while one is pending | No increase |

## Counter-metric thinking

- **Payment volume per bank.** F2 moves volume away from a partner during outages. That's the point, but we report it to partnerships every week so it's never a surprise.
- **"Date passed" rate on F3.** If refunds arrive after the date we promised, F3 *creates* distrust. Target: < 1%.
