<div align="center">

# 💳 PayClarity

### Recovering trust after failed UPI payments: a product case study from problem to launch

[![Live prototype](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://payclarity.streamlit.app/)
[![CI](https://github.com/ArunVijayNura/payclarity/actions/workflows/ci.yml/badge.svg)](https://github.com/ArunVijayNura/payclarity/actions/workflows/ci.yml)
![Type](https://img.shields.io/badge/type-PM%20case%20study-6E3560)
![Domain](https://img.shields.io/badge/domain-payments%20%C2%B7%20UPI-1f6feb)
![License](https://img.shields.io/badge/license-MIT-green)

**[▶ Try the prototype](https://payclarity.streamlit.app/)** · **[Read the PRD](docs/04-prd.md)** · **[See the metrics](docs/05-metrics.md)**

</div>

---

## The problem in 30 seconds

When a UPI payment fails, almost every payment app shows the same thing: *"Payment failed. Please try again later."* It doesn't say what went wrong, whether the money left the account, or what to do next.

Discovery found that **62% of failures are caused by a bank or the network**, not the user, and **70% of failed payments are simply abandoned**. The worst case is "money debited, status pending": users who hit one were **2.8× as likely to stop using the app** the next month.

**PayClarity** turns every failure into a clear next step: a plain-language message for each failure reason, a **switch-bank nudge** when the user's bank is having an outage (switching works 94% of the time vs 21% for retrying), and a **pending-debit tracker** that tells users their money is safe and when it will be back.

**Goal:** cut abandonment after a failure by **5%** and inactivity after a pending debit by **25%**, without more support contacts or PIN lockouts.

<p align="center"><img src="docs/img/messages.jpg" alt="Today's failure message vs PayClarity" width="92%"></p>

## The case study, step by step

Each step is a short page, about a 2-minute read.

| | Step | What's inside | PM skill |
|:-:|---|---|---|
| 1 | **[Problem](docs/01-problem.md)** | Who's affected, how big it is, the goal, what's out of scope | Problem framing · sizing |
| 2 | **[Discovery](docs/02-discovery.md)** | Personas, journey of a failed payment, five findings | User empathy · research synthesis |
| 3 | **[Prioritisation](docs/03-prioritisation.md)** | Ten ideas scored with RICE, and where we overrode the score | Prioritisation · trade-offs |
| 4 | **[PRD](docs/04-prd.md)** | Goals, user stories, requirements, edge cases, compliance, risks | Spec writing |
| 5 | **[Metrics](docs/05-metrics.md)** | North star, metric tree, guardrails, counter-metrics | Metric design |
| 6 | **[Experiment](docs/06-experiment.md)** | Hypothesis, sample size with clustering, decision rules, threats | Experimentation |
| 7 | **[Prototype](docs/07-prototype.md)** | Live app: failure analysis, new messages, outage detector, impact model | Shipping · working with engineering |
| 8 | **[Launch & review](docs/08-launch-and-review.md)** | Rollout, checklist, stakeholders, mock post-launch review, roadmap | Go-to-market · iteration |

## Five decisions worth discussing

1. **North star is "payment intents completed", not failure rate.** Banks decide most failures; we decide what happens after one. → [Metrics](docs/05-metrics.md#north-star-payment-intents-completed)
2. **Overriding RICE for the pending-debit tracker.** It scores lower than a quick PIN fix, but targets the finding with the biggest effect on retention. → [Prioritisation](docs/03-prioritisation.md#decision)
3. **Tune the outage detector for trust, not accuracy.** 30% failure rate over 8+ attempts catches 86% of outages with 84% precision; looser settings would teach users to ignore the nudge. → [Prototype](docs/07-prototype.md#the-detector-trade-off)
4. **Refund dates come from the rule, never a model.** A wrong promise about money is worse than no promise. → [PRD](docs/04-prd.md#requirements)
5. **Randomise by user and stratify by bank.** Outages are lumpy; one big outage in one arm would decide the test on its own. → [Experiment](docs/06-experiment.md#design)

## The prototype

| Why payments fail | What happens after a failure |
|---|---|
| <img src="docs/img/failures.jpg" alt="Failure reasons"> | <img src="docs/img/next.jpg" alt="What happens next"> |

| Bank-health monitor (outage detector) | Impact model & experiment planner |
|---|---|
| <img src="docs/img/monitor.jpg" alt="Bank-health monitor"> | <img src="docs/img/impact.jpg" alt="Impact and experiment"> |

**Under the hood:** a synthetic month of 96,059 UPI payments from 6,000 users with bank outages built in, a threshold-based outage detector with measured precision and recall, a message library that adapts to each user's situation, an impact model with every assumption named, and a sample-size calculator, all tested in CI.

```bash
git clone https://github.com/ArunVijayNura/payclarity.git && cd payclarity
pip install -e ".[dev]"
pytest -q                     # 11 tests
streamlit run app/app.py      # open http://localhost:8501
```

## A note on honesty

Real payment data isn't public. All numbers come from a [synthetic generator](src/payclarity/data.py) whose assumptions are written in the code. Personas are **illustrative composites**, impact figures rest on **named planning assumptions**, and the post-launch review is a **mock** that shows the format, not real results. This is an independent case study about UPI payment apps in general; it isn't affiliated with any company.

## Repo map

```
docs/              the 8-step case study (start here)
app/app.py         live prototype (Streamlit)
src/payclarity/    data · analysis & outage detector · messages · impact model · experiment sizing
tests/             unit tests, run in CI
```

---

<sub>Built by [Arun Vijay](https://github.com/ArunVijayNura) · MIT licence</sub>
