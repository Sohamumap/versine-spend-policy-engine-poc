from policy import Engine, sign
KEY = b"owner-device-key (demo only)"
rules = {"agents": {"ops-bot": {"per_request_max": 500, "daily_max": 1200}, "travel-bot": {"per_request_max": 900, "daily_max": 900}},
         "trusted_payees": ["aws", "acme-supplies", "united-airlines", "contractor-lena"], "max_batch": 100}
eng = Engine(rules, sign(rules, KEY), KEY)
reqs = [
    {"agent": "ops-bot", "day": "2026-12-16", "payee": "aws", "amount": 320},
    {"agent": "ops-bot", "day": "2026-12-16", "payee": "acme-supplies", "amount": 480},
    {"agent": "ops-bot", "day": "2026-12-16", "payee": "acme-supplies", "amount": 450},
    {"agent": "ops-bot", "day": "2026-12-16", "payee": "new-vendor-llc", "amount": 40},
    {"agent": "travel-bot", "day": "2026-12-16", "payee": "united-airlines", "amount": 1450},
    {"agent": "ops-bot", "day": "2026-12-17", "batch": [{"payee": "contractor-lena", "amount": 4}] * 101},
    {"agent": "ops-bot", "day": "2026-12-17", "payee": "aws", "amount": 10, "changes_rules": True},
    {"agent": "rogue-bot", "day": "2026-12-17", "payee": "aws", "amount": 5},
]
for r in reqs:
    d, why = eng.check(r)
    what = f"{len(r['batch'])} payments" if "batch" in r else f"{r['amount']} to {r['payee']}"
    print(f"{d:10} {r['agent']:10} {what:28} {why}")
tampered = dict(rules, trusted_payees=rules["trusted_payees"] + ["attacker"])
try:
    Engine(tampered, sign(rules, KEY), KEY)
except PermissionError as e:
    print("\nAgent edited the rules file:", e)
