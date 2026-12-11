# 4 · PRD: PayClarity v1

← [Prioritisation](03-prioritisation.md) · Next: [Metrics →](05-metrics.md)

| | |
|---|---|
| **Status** | Ready for review (case study) |
| **Team** | PM, payments engineering (2), Android/iOS (2), design, content design, data science, bank partnerships, legal/compliance |
| **Target** | Experiment in 6 weeks; full rollout one quarter after |

## Goals

1. Cut abandonment after a failed payment from **70.2% to ≤ 66.7%**
2. Cut users going inactive after a pending debit from **16.4% to ≤ 12.3%**
3. Don't increase support contacts, PIN lockouts or payment time (see [guardrails](05-metrics.md#guardrails))

## Non-goals

- Making banks or the network more reliable
- Merchant-side screens (v2)
- Cards, wallets, net banking

## User stories

- **As Meena**, when my money is debited but the payment fails, I want to know my money is safe and when it will be back, **so that** I don't panic or go back to cash.
- **As Rahul**, when my bank is down, I want the app to suggest my other account, **so that** I can pay in seconds instead of retrying.
- **As anyone**, when a payment fails because of something I can fix, I want to be told exactly what to do, **so that** I can finish paying.
- **As a support agent**, I want to see the same failure reason the user saw, **so that** I don't have to ask them to describe it.

## Requirements

| ID | Requirement | Priority |
|---|---|:-:|
| **F1 · Clear failure messages** | | |
| F1.1 | Map every UPI failure code to one of six reasons (see [messages.py](../src/payclarity/messages.py)) | P0 |
| F1.2 | Each message says what happened, whether money was debited, and **one** primary action | P0 |
| F1.3 | Never blame the user for a bank or network problem | P0 |
| F1.4 | Wrong-PIN message shows tries left and a "Forgot PIN?" link | P1 |
| F1.5 | Messages available in the app's supported languages at launch | P0 |
| **F2 · Switch-bank nudge** | | |
| F2.1 | Bank-health monitor: flag a bank when its failure rate in the last hour is ≥ 30% over ≥ 8 attempts (tunable) | P0 |
| F2.2 | If the user's bank is flagged **and** they have another linked account, make "Pay from <other bank>" the primary action | P0 |
| F2.3 | If they have no other account, offer "Retry in a few minutes (we'll remind you)" | P1 |
| F2.4 | Never name a bank as "down"; say "isn't responding right now" | P0 |
| **F3 · Pending-debit tracker** | | |
| F3.1 | When a payment times out after a debit, show "Money is safe: completes or returns by <date>" | P0 |
| F3.2 | The date comes from the regulator's turnaround-time rule for failed-payment reversals, never a guess | P0 |
| F3.3 | Push notification when the payment completes or the money is returned | P0 |
| F3.4 | Tracker card on the home screen until resolved; one tap to raise a complaint if the date passes | P1 |

## Edge cases

- **Both of the user's banks are degraded:** don't suggest switching; show F2.3.
- **Pending payment completes after the user paid again (double payment):** F3.3 notification says so and links to the refund flow.
- **Detector flags a bank that's fine (false flag):** the user switches unnecessarily. Low cost, but we cap precision ≥ 80% (see [metrics](05-metrics.md)).
- **Unknown failure code:** fall back to today's generic message, and log it so the mapping can be extended.

## Privacy and compliance

- Bank-health uses **aggregate** failure rates per bank; no individual user data leaves the payment flow.
- Refund dates and complaint routes must follow the regulator's rules; legal signs off on every message.
- Bank partnerships reviews F2 before launch: we're steering volume away from a partner during its outages.

## Risks

| Risk | Mitigation |
|---|---|
| Banks object to the switch nudge | Neutral wording (F2.4), share outage data with them, pre-launch review |
| More retries → more wrong-PIN lockouts | Guardrail metric; F1.4 shows tries left |
| Refund date is wrong and users lose more trust | F3.2: date from the rule, not a model; monitor "date passed" rate |
| Detector is noisy at low volume | Minimum attempts (F2.1); tune with the [prototype](07-prototype.md) |
