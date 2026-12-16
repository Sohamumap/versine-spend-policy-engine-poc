import pytest
from policy import Engine, sign, APPROVE, ASK, DENY
K = b"k"
R = {"agents": {"a": {"per_request_max": 100, "daily_max": 150}}, "trusted_payees": ["p"], "max_batch": 3}
req = lambda amt, payee="p", day="d", **kw: dict({"agent": "a", "day": day, "payee": payee, "amount": amt}, **kw)

def eng():
    return Engine(R, sign(R, K), K)

def test_approve_and_velocity():
    e = eng()
    assert e.check(req(90))[0] == APPROVE
    assert e.check(req(90))[0] == ASK  # 180 > daily 150
    assert e.check(req(90, day="d2"))[0] == APPROVE

def test_caps_and_payees():
    assert eng().check(req(101))[0] == ASK
    assert eng().check(req(10, payee="x"))[0] == ASK

def test_batch_limit():
    assert eng().check({"agent": "a", "day": "d", "batch": [{"payee": "p", "amount": 1}] * 4})[0] == DENY

def test_unknown_agent_and_rule_change():
    assert eng().check(dict(req(1), agent="z"))[0] == DENY
    assert eng().check(req(1, changes_rules=True))[0] == DENY

def test_tampered_rules_refused():
    with pytest.raises(PermissionError):
        Engine(dict(R, max_batch=999), sign(R, K), K)
