import pytest

from payclarity.analysis import bank_health, detector_quality, failure_breakdown, headline
from payclarity.data import FAILURE_REASONS, generate_attempts, user_outcomes
from payclarity.experiment import sample_size_per_arm
from payclarity.impact import Assumptions, recovered_payments, retained_users
from payclarity.messages import MESSAGES, render


@pytest.fixture(scope="module")
def data():
    df = generate_attempts(n_users=1500, seed=3)
    return df, user_outcomes(df, seed=3)


def test_generator_is_deterministic():
    a, b = generate_attempts(200, seed=1), generate_attempts(200, seed=1)
    assert a.equals(b)


def test_only_failures_have_reasons_and_outcomes(data):
    df, _ = data
    ok = df[~df["failed"]]
    assert (ok["reason"] == "none").all()
    assert not ok["abandoned"].any() and not ok["recovered"].any()
    fail = df[df["failed"]]
    assert (fail["abandoned"] != fail["recovered"]).all()  # every failure ends one way or the other


def test_failure_shares_sum_to_one(data):
    b = failure_breakdown(data[0])
    assert b["share_of_failures"].sum() == pytest.approx(1.0)


def test_outages_fail_more_often(data):
    h = headline(*data)
    assert h["failure_rate_degraded"] > 3 * h["failure_rate_normal"]


def test_pending_debit_users_churn_more(data):
    h = headline(*data)
    assert h["inactive_after_pending"] > h["inactive_no_pending"]


def test_stricter_detector_trades_recall_for_precision(data):
    df, _ = data
    loose = detector_quality(bank_health(df, threshold=0.15, min_attempts=3))
    strict = detector_quality(bank_health(df, threshold=0.45, min_attempts=10))
    assert loose["recall"] >= strict["recall"]
    assert strict["precision"] >= loose["precision"]


def test_impact_grows_with_assumptions(data):
    df, users = data
    low = recovered_payments(df, Assumptions(f2_switch_rate=0.1))["payments_recovered"].sum()
    high = recovered_payments(df, Assumptions(f2_switch_rate=0.8))["payments_recovered"].sum()
    assert high > low
    assert retained_users(users, Assumptions(f3_inactive_reduction=0.0))["users_retained"] == 0


def test_every_failure_reason_has_a_message():
    assert set(MESSAGES) == set(FAILURE_REASONS)


def test_messages_follow_copy_rules():
    for reason in MESSAGES:
        for second in (True, False):
            m = render(reason, second)
            assert m.title and m.body and m.money_status and m.primary_action
            assert "{" not in m.body + m.money_status  # all placeholders filled
            if not second:
                assert not m.primary_action.startswith("Pay from")  # never offer an account they don't have


def test_pending_message_promises_money_is_safe():
    assert "safe" in render("timeout_pending", True).money_status.lower()


def test_sample_size_reference_value():
    # 40% -> 34% at alpha 0.05, power 0.8: about 1,030 per arm (standard two-proportion formula).
    assert 1000 < sample_size_per_arm(0.40, 0.15) < 1060
