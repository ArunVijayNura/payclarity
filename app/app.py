"""PayClarity prototype: why UPI payments fail, what the new experience looks like, and what it's worth.

    streamlit run app/app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd  # noqa: E402
import plotly.express as px  # noqa: E402
import streamlit as st  # noqa: E402

from payclarity.analysis import bank_health, detector_quality, failure_breakdown, headline  # noqa: E402
from payclarity.data import REASON_LABEL, generate_attempts, user_outcomes  # noqa: E402
from payclarity.experiment import sample_size_per_arm, weeks_to_run  # noqa: E402
from payclarity.impact import Assumptions, recovered_payments, retained_users  # noqa: E402
from payclarity.messages import GENERIC_TODAY, MESSAGES, render  # noqa: E402

st.set_page_config(page_title="PayClarity · Failed-payment recovery", page_icon="💳", layout="wide")


@st.cache_data(show_spinner="Generating a month of synthetic UPI payments…")
def load():
    df = generate_attempts()
    return df, user_outcomes(df)


df, users = load()
h = headline(df, users)

st.title("💳 PayClarity · Recovering trust after failed UPI payments")
st.caption("Prototype from a PM case study · one month of synthetic payments · "
           "[read the case study](https://github.com/ArunVijayNura/payclarity#readme)")

k1, k2, k3, k4 = st.columns(4)
k1.metric("Payment attempts", f"{h['attempts']:,}")
k2.metric("Failed", f"{h['failure_rate']:.1%}")
k3.metric("Failures that aren't the user's fault", f"{h['technical_share']:.0%}")
k4.metric("Failed payments abandoned", f"{h['abandon_rate']:.0%}")

t1, t2, t3, t4, t5 = st.tabs(["🔍 Why payments fail", "😟 What happens next", "💬 The new experience",
                              "🏦 Bank-health monitor", "📈 Impact & experiment"])

with t1:
    b = failure_breakdown(df).reset_index()
    b["Who can fix it"] = b["fault"].map({"technical": "Bank / network", "user": "User"})
    fig = px.bar(b.sort_values("share_of_failures"), x="share_of_failures", y="reason", color="Who can fix it",
                 orientation="h", labels={"share_of_failures": "Share of failures", "reason": ""},
                 color_discrete_map={"Bank / network": "#c0392b", "User": "#2980b9"},
                 category_orders={"Who can fix it": ["Bank / network", "User"]})
    fig.update_xaxes(tickformat=".0%")
    st.plotly_chart(fig, width="stretch")
    st.dataframe(
        b[["reason", "Who can fix it", "failures", "share_of_failures", "abandon_rate", "value_lost"]],
        hide_index=True, width="stretch",
        column_config={
            "reason": "Reason", "failures": "Failures",
            "share_of_failures": st.column_config.NumberColumn("Share", format="percent"),
            "abandon_rate": st.column_config.NumberColumn("Gave up", format="percent"),
            "value_lost": st.column_config.NumberColumn("Value abandoned (₹)", format="localized"),
        },
    )
    st.info(f"**{h['technical_share']:.0%} of failures are caused by banks or the network**, yet today every failure "
            f"shows the same message: *\"{GENERIC_TODAY}\"*")

with t2:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("A pending debit drives users away")
        d = pd.DataFrame({"Users who…": ["had a pending debit", "had no pending debit"],
                          "Inactive next month": [h["inactive_after_pending"], h["inactive_no_pending"]]})
        f = px.bar(d, x="Users who…", y="Inactive next month", text_auto=".0%", color="Users who…",
                   color_discrete_sequence=["#c0392b", "#7f8c8d"])
        f.update_yaxes(tickformat=".0%")
        f.update_layout(showlegend=False)
        st.plotly_chart(f, width="stretch")
        st.caption(f"{h['users_with_pending']:.0%} of users saw at least one 'money debited, status pending' failure "
                   f"this month. They were {h['inactive_after_pending'] / h['inactive_no_pending']:.1f}× as likely to go inactive.")
    with c2:
        st.subheader("During outages, switching bank works")
        d = pd.DataFrame({"Retry with…": ["same bank", "another bank"],
                          "Success": [h["same_bank_retry_success_outage"], h["other_bank_retry_success"]]})
        f = px.bar(d, x="Retry with…", y="Success", text_auto=".0%", color="Retry with…",
                   color_discrete_sequence=["#7f8c8d", "#27ae60"])
        f.update_yaxes(tickformat=".0%")
        f.update_layout(showlegend=False)
        st.plotly_chart(f, width="stretch")
        st.caption(f"Yet only {h['switch_rate_when_possible']:.0%} of users with a second linked account switch "
                   "after a bank-side failure. Nobody tells them to.")

with t3:
    st.write("Pick a failure to compare what users see **today** with the **PayClarity** message.")
    reason = st.selectbox("Failure reason", list(MESSAGES), format_func=lambda r: REASON_LABEL[r])
    second = st.toggle("User has a second bank account linked", value=True)
    m = render(reason, second)
    a, b_ = st.columns(2)
    with a:
        st.markdown("##### Today")
        st.error(f"**{GENERIC_TODAY}**")
        st.caption("Doesn't say what went wrong, whether money left the account, or what to do.")
    with b_:
        st.markdown("##### With PayClarity")
        with st.container(border=True):
            st.markdown(f"**{m.title}**")
            st.write(m.body)
            st.success(f"💰 {m.money_status}")
            st.button(m.primary_action, type="primary", key=f"btn-{reason}-{second}")
        st.caption("Copy rules: what happened · is my money safe · one next step · never blame the user for a system problem.")

with t4:
    st.write("The switch-bank nudge (F2) only works if we know a bank is struggling. This monitor flags a bank "
             "when its failure rate in an hour crosses a threshold.")
    c1, c2 = st.columns(2)
    thr = c1.slider("Flag a bank when hourly failure rate ≥", 0.10, 0.60, 0.30, 0.05)
    mn = c2.slider("…and it had at least this many attempts", 3, 30, 8)
    bh = bank_health(df, threshold=thr, min_attempts=mn)
    q = detector_quality(bh)
    m1, m2, m3 = st.columns(3)
    m1.metric("Real outages caught (recall)", f"{q['recall']:.0%}")
    m2.metric("Flags that were real (precision)", f"{q['precision']:.0%}")
    m3.metric("Bank-hours flagged this month", q["flagged_hours"])
    st.caption("Trade-off: a missed outage leaves users stuck retrying a dead bank; a false flag nudges someone to switch "
               "when they didn't need to. A false flag is cheap, but too many teach users to ignore the nudge.")
    bank = st.selectbox("Bank", sorted(df["bank"].unique()))
    one = bh[bh["bank"] == bank].copy()
    one["day"] = one["window"] / 24
    one["Status"] = one["flagged"].map({True: "Flagged as degraded", False: "Normal"})
    f = px.scatter(one, x="day", y="failure_rate", color="Status", size="attempts",
                   color_discrete_map={"Flagged as degraded": "#c0392b", "Normal": "#95a5a6"},
                   labels={"day": "Day of month", "failure_rate": "Hourly failure rate"})
    f.add_hline(y=thr, line_dash="dash")
    f.update_yaxes(tickformat=".0%")
    st.plotly_chart(f, width="stretch")

with t5:
    st.write("Every uplift below is a **planning assumption**, written down before building. The A/B test replaces them.")
    c1, c2, c3 = st.columns(3)
    a = Assumptions(
        f1_extra_retry_user_fixable=c1.slider("F1: extra retries on user-fixable failures", 0.0, 0.4, 0.15, 0.05),
        f2_switch_rate=c2.slider("F2: users who take the switch-bank nudge", 0.1, 0.9, 0.45, 0.05),
        f2_detector_recall=q["recall"],
        f3_inactive_reduction=c3.slider("F3: fewer users lost after a pending debit", 0.0, 0.7, 0.35, 0.05),
    )
    rp = recovered_payments(df, a)
    ru = retained_users(users, a)
    m1, m2, m3 = st.columns(3)
    m1.metric("Payments recovered / month", f"{int(rp['payments_recovered'].sum()):,}")
    m2.metric("Value recovered / month", f"₹{int(rp['value_inr'].sum()):,}")
    m3.metric("Users kept active / month", f"{ru['users_retained']:,}", help=f"of {ru['inactive_now']} lost after a pending debit")
    st.dataframe(rp, hide_index=True, width="stretch", column_config={
        "feature": "Feature", "payments_recovered": "Payments recovered",
        "value_inr": st.column_config.NumberColumn("Value (₹)", format="localized")})
    st.caption(f"Sample: {users.shape[0]:,} users. Scale linearly for a real user base; that's exactly why the "
               "assumptions must be tested before anyone quotes these numbers.")

    st.divider()
    st.subheader("Experiment planner: abandonment after a failure")
    c1, c2, c3 = st.columns(3)
    base = c1.number_input("Baseline: failed payments abandoned", 0.05, 0.95, round(h["abandon_rate"], 3), 0.01, format="%.3f")
    lift = c2.slider("Relative reduction to detect", 0.03, 0.30, 0.05, 0.01)
    weekly = c3.number_input("Failed payments / week in test (both arms)", 100, 10_000_000, 14_600, 100)
    n = sample_size_per_arm(base, lift)
    st.metric("Failed payments per arm", f"{n:,}", f"{weeks_to_run(n, weekly)} week(s) at this volume", delta_color="off")
    st.caption("Default volume: an illustrative 50,000-user test slice (~1.26 failures per user per month). Failures from the same "
               "user are correlated, so the case study inflates this by 1.3×; see the experiment plan.")
