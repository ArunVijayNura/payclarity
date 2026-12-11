# 7 · Prototype

← [Experiment](06-experiment.md) · Next: [Launch & review →](08-launch-and-review.md)

**[▶ Open the live prototype](https://payclarity.streamlit.app/)**

The prototype is what a PM would bring to a design review and an engineering kickoff: it makes the problem concrete, shows the new experience side by side with today's, and lets the team argue about thresholds with real trade-offs on screen.

## Five tabs

| Tab | What it shows | Who it's for |
|---|---|---|
| 🔍 **Why payments fail** | Failure reasons, who can fix each, how often users give up | Leadership, design |
| 😟 **What happens next** | Pending debits → 2.8× inactivity; switching bank → 94% vs 21% success | Everyone (the "why now") |
| 💬 **The new experience** | Today's message vs PayClarity's, for each failure reason, with and without a second bank | Design, content, legal |
| 🏦 **Bank-health monitor** | Tune the outage detector and watch recall vs precision move | Engineering, data science |
| 📈 **Impact & experiment** | Change the planning assumptions and see payments recovered; size the A/B test | PM, finance, leadership |

<p align="center"><img src="img/messages.jpg" alt="Today's message vs PayClarity" width="90%"></p>

## The detector trade-off

F2 is only as good as the bank-health monitor. Moving the sliders shows the choice clearly:

| Flag when hourly failure rate ≥ | Min attempts | Outages caught | Flags that were real |
|:-:|:-:|:-:|:-:|
| 20% | 5 | 97% | 38% |
| 25% | 10 | 80% | 72% |
| **30%** | **8** | **86%** | **84%** |
| 30% | 15 | 53% | 97% |

**Chosen: 30% over at least 8 attempts.** A false flag only costs a user one unnecessary switch, but at 38% precision users would learn to ignore the nudge. A strict detector is accurate but misses half the outages, when users need help most.

## Impact with the planning assumptions

In the 6,000-user synthetic month, using the default assumptions:

| Feature | Payments recovered | Value |
|---|:-:|:-:|
| F1 Clear failure message + next step | 188 | ₹2.3 lakh |
| F2 Switch-bank nudge during outages | 198 | ₹2.3 lakh |
| F3 Pending-debit tracker | 62 users kept active (of 178 lost) | — |

That's **7.3% of abandoned payments recovered**, above the 5% goal, *if* the assumptions hold. Every uplift is an assumption until the [experiment](06-experiment.md) replaces it, which is why they're sliders and not facts.

## How it's built

- [`data.py`](../src/payclarity/data.py): synthetic UPI attempts with bank outages, failure reasons and what users did next
- [`analysis.py`](../src/payclarity/analysis.py): failure breakdown, headline numbers, the bank-health detector and its precision/recall
- [`messages.py`](../src/payclarity/messages.py): the message for every failure reason, adapted to the user's situation
- [`impact.py`](../src/payclarity/impact.py): impact model with every assumption named
- [`experiment.py`](../src/payclarity/experiment.py): two-proportion sample-size calculator
- 11 tests in CI, including one that checks every message follows the copy rules
