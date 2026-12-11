# 3 · Prioritisation

← [Discovery](02-discovery.md) · Next: [PRD →](04-prd.md)

## Ideas considered

Ten ideas came out of discovery. Each was scored with **RICE** (Reach × Impact × Confidence ÷ Effort).

- **Reach:** share of monthly active users who hit this situation in a month (from the synthetic data)
- **Impact:** effect on completing the payment or keeping the user (3 = big, 2 = medium, 1 = small, 0.5 = minimal)
- **Confidence:** how strong the evidence is
- **Effort:** engineering + design person-months

| # | Idea | Reach | Impact | Confidence | Effort | **RICE** |
|---|---|:-:|:-:|:-:|:-:|:-:|
| A | **Clear failure message + one next step**, per failure reason | 68% | 1 | 80% | 1 | **54** |
| B | **Pending-debit tracker:** "your money is safe, back by <date>", with updates | 18% | 3 | 80% | 2 | **22** |
| C | **Switch-bank nudge** when the user's bank is degraded (needs a bank-health monitor) | 21% | 2 | 70% | 2 | **15** |
| D | "Forgot PIN?" shortcut after a wrong PIN | 20% | 1 | 70% | 0.5 | **28** |
| E | Prompt users to link a second bank account | 63% | 0.5 | 50% | 1 | **16** |
| F | Apology cashback after a failed payment | 68% | 0.5 | 30% | 1 | **10** |
| G | Outage banner on the home screen | 21% | 0.5 | 60% | 1 | **6** |
| H | Live chat support for failed payments | 68% | 1 | 50% | 6 | **6** |
| I | Show balance before paying | 22% | 0.5 | 50% | 1 | **6** |
| J | Auto-retry in the background when the bank recovers | 21% | 2 | 40% | 4 | **4** |

## Decision

**v1 = A + B + C, shipped as three features of one project (F1, F3, F2 in the PRD). D folds into A.**

- **A (F1)** is cheap and reaches everyone who fails. It's also the foundation: B and C are just better versions of specific messages.
- **D** isn't a separate feature: the wrong-PIN message in A includes the "Forgot PIN?" link.
- **B (F3)** scores lower than D on RICE, but it targets the finding with the biggest effect on retention (2.8× inactivity). RICE undercounts *trust*, so we override it on purpose and say so.
- **C (F2)** goes before **E**, even though E scores 1 point higher, because E only pays off once C exists. Linking a second account is worth little until the app tells you when to use it. E is the first item in **Next**.

## Trade-offs we accepted

- **J (auto-retry) is out.** UPI needs the user's PIN for each payment, so a background retry would need a new consent flow and network approval. Low confidence, high effort.
- **F (cashback) is out.** It treats the symptom, costs money on every failure, and could teach users that failures pay.
- **H (live chat) is out for v1.** Better messages should cut support contacts; we'll measure that first (see [guardrails](05-metrics.md#guardrails)).
- **C depends on a detector we have to build.** A bad detector either misses outages or nudges people away from banks that are fine. The [prototype](07-prototype.md) shows the trade-off.
