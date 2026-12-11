# 2 · Discovery

← [Problem](01-problem.md) · Next: [Prioritisation →](03-prioritisation.md)

## Personas (illustrative composites)

| | **Meena, 52** · new to UPI | **Rahul, 27** · heavy user | **Imran, 38** · shop owner |
|---|---|---|---|
| Uses UPI for | Vegetables, auto fares, sending money to her son | Everything: food, bills, splitting rent | Receiving payments at his counter |
| Bank accounts linked | One | Two | One (business) |
| Their worst moment | Money left her account, the app said "failed", and nobody could tell her when it would return. She went back to cash. | Retried 4 times at a restaurant while his bank was down. Never thought to use his other account. | A customer's payment is "pending". Did he get paid? Can he let them leave? |
| What they need | "Is my money safe?" | "What should I do *right now*?" | "Am I getting paid?" (out of scope for v1) |

## Journey of a failed payment, today

| Step | What the user does | What they feel | What the app shows |
|---|---|---|---|
| 1 | Scans QR, enters amount and PIN | Routine | Spinner |
| 2 | Waits 10–30 seconds | Impatient, people waiting | Spinner |
| 3 | Sees the failure | Confused, embarrassed | "Payment failed. Please try again later." |
| 4 | Retries the same way | Hopeful | Same message (if the bank is down) |
| 5 | Gets a debit SMS from the bank | **Alarmed** | Nothing. The app still says "failed". |
| 6 | Pays cash, calls support, or gives up | Distrust | — |

**Steps 3 and 5 are where trust is lost.** The app knows more than it says.

## Five findings

1. **Most failures aren't the user's fault, but get the same message.** 62% are caused by a bank or the network. The user can't tell whether to retry, fix something, or wait.

2. **"Money debited, status pending" is the trust killer.** 18% of users hit one in a month. They were **2.8× as likely** to go inactive the next month (16.4% vs 5.9%). The money almost always comes back automatically, but the user isn't told that or when.

3. **Bank outages concentrate failures, and switching bank fixes them.** During degraded hours a bank's failure rate jumps from **6.5% to 56%**, and 20% of all failures happen then. Retrying the same bank works **21%** of the time; switching to another linked account works **94%**. Only **6%** of users who could switch actually do.

4. **User-fixable failures are abandoned because the fix isn't obvious.** "Not enough balance" is abandoned 84% of the time and "daily limit reached" 95%, even though paying from another account would solve both.

5. **New users struggle most.** People new to UPI fail **12.6%** of the time vs **7.2%** for regular users, mostly because of wrong PINs, and they're the most likely to go back to cash.

### What failures look like (synthetic month)

| Reason | Share of failures | Who can fix it | Gave up |
|---|:-:|---|:-:|
| Bank server down | 37.5% | Bank / network | 72% |
| Wrong UPI PIN | 18.3% | User | 34% |
| Timed out: money debited, status pending | 16.3% | Bank / network | 82% |
| Not enough balance | 14.0% | User | 84% |
| Receiver's bank issue | 7.8% | Bank / network | 76% |
| Daily limit reached | 6.0% | User | 95% |

*Synthetic data; see the [generator](../src/payclarity/data.py) and the [analysis](../src/payclarity/analysis.py).*
