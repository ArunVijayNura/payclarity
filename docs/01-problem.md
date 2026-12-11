# 1 · Problem

← [Home](../README.md) · Next: [Discovery →](02-discovery.md)

## The situation

UPI is the default way to pay in India: scan a QR code, enter a PIN, done. Apps like Google Pay, PhonePe and Paytm all sit on the same rails. When it works, nobody notices. When it fails, the user is standing at a shop counter with a spinner, and every app shows some version of the same message:

> **"Payment failed. Please try again later."**

That message doesn't say **what** went wrong, **whether the money left the account**, or **what to do next**.

## Who is affected

| Who | What happens to them |
|---|---|
| **People paying** | Retry blindly, pay twice, or give up and pay cash. Worst case: money is debited, the payment is "pending", and they don't know if it will come back. |
| **Merchants** | An awkward wait at the counter, or a dispute about whether they were paid |
| **The payment app** | Lost payments, support tickets, and users who quietly go back to cash or switch apps |

## How big is it (synthetic sample: 6,000 users, one month)

| | |
|---|---|
| Payment attempts | **96,059** |
| Attempts that failed | **7.9%** |
| Failures caused by a bank or the network, not the user | **62%** |
| Failed payments the user gave up on | **70%** (₹65.8 lakh) |
| Users who hit a "money debited, status pending" failure | **18%** |
| …of whom went inactive the next month | **16.4% vs 5.9%** for everyone else (**2.8×**) |

The app can't stop banks from going down. **But it fully controls what happens after a failure**, and today that moment is wasted.

## Goal

**PayClarity:** turn every failed payment into a clear next step, so more payments are completed and fewer users lose trust.

| Goal | Today | Target |
|---|:-:|:-:|
| Failed payments abandoned | 70.2% | **≤ 66.7%** (−5% relative) |
| Users going inactive after a pending debit | 16.4% | **≤ 12.3%** (−25% relative) |

## Out of scope

- Making banks more reliable (that's a partnerships and network problem)
- Merchant-side experience (noted as a follow-up in the [roadmap](08-launch-and-review.md#roadmap))
- Card, wallet and net-banking failures; UPI only for v1

## About the data

Real payment data isn't public. All numbers come from the project's [synthetic generator](../src/payclarity/data.py), whose assumptions are written in the code. Treat them as a realistic illustration of the problem's shape, not as facts about any real app, bank or network. This is an independent case study, not affiliated with any company.
