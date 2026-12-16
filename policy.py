"""Spend policy engine for AI agents that make payments.

The human owner signs a set of standing rules (HMAC). Every payment request an agent makes is
checked against the signed rules: per-agent caps, daily velocity, trusted payees and bulk
batch size. Agents can propose a rule change but cannot apply one: a changed rule set whose
signature doesn't verify is refused outright."""
import hashlib, hmac, json

APPROVE, ASK, DENY = "approve", "ask_owner", "deny"


def sign(rules, key):
    return hmac.new(key, json.dumps(rules, sort_keys=True).encode(), hashlib.sha256).hexdigest()


def verify(rules, sig, key):
    return hmac.compare_digest(sign(rules, key), sig)


class Engine:
    def __init__(self, rules, sig, key):
        if not verify(rules, sig, key):
            raise PermissionError("rule set signature invalid: refusing to load")
        self.rules, self.spent = rules, {}

    def check(self, req):
        r = self.rules
        agent = r["agents"].get(req["agent"])
        if agent is None:
            return DENY, "agent not registered"
        items = req.get("batch") or [req]
        if len(items) > r["max_batch"]:
            return DENY, f"batch of {len(items)} exceeds limit {r['max_batch']}"
        total = sum(i["amount"] for i in items)
        day_key = (req["agent"], req["day"])
        spent_today = self.spent.get(day_key, 0)
        if any(i["amount"] <= 0 for i in items):
            return DENY, "non-positive amount"
        if total > agent["per_request_max"]:
            return ASK, f"{total:.2f} above per-request cap {agent['per_request_max']:.2f}"
        if spent_today + total > agent["daily_max"]:
            return ASK, f"daily total would be {spent_today + total:.2f}, cap {agent['daily_max']:.2f}"
        new_payees = [i["payee"] for i in items if i["payee"] not in r["trusted_payees"]]
        if new_payees:
            return ASK, f"payee not on trusted list: {', '.join(sorted(set(new_payees)))}"
        if req.get("changes_rules"):
            return DENY, "agents cannot change spending rules"
        self.spent[day_key] = spent_today + total
        return APPROVE, f"within rules ({total:.2f})"
