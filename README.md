# Signed spend policy engine for AI agents

**An independent proof of concept for Versine, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Versine. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Versine builds payment infrastructure for AI agents, so agents can pay vendors and people within limits that their owners set, including standing rules, per-agent caps, trusted contacts and bulk payouts.

## The problem I think you face

Once an agent can move money, the rules around it matter more than the agent. The failure cases are predictable: an agent splits a large payment to stay under a per-request cap, pays a new payee it was tricked into adding, sends a huge bulk batch, or, worst of all, edits its own limits. Rules that live in a config file the agent can write to aren't rules at all.

## What this proof of concept does

- Loads standing rules only if the owner's HMAC signature verifies, so an agent that edits the rules file gets refused outright.
- Checks every request against per-agent per-request caps and daily velocity, which catches split payments.
- Sends payments to unknown payees and anything over a cap to the owner for a decision, rather than approving or silently denying.
- Limits bulk batches to a maximum size (100 in the demo) and denies any request that tries to change rules.

## How it works

```mermaid
flowchart TD
    O[Owner sets rules on their device] --> S[Sign rules with owner key]
    S --> L{Signature valid at load?}
    L -->|no| X[Refuse to run]
    L -->|yes| E[Engine ready]
    A[Agent payment request] --> E
    E --> C1{Registered agent? batch <= 100? amount > 0?}
    C1 -->|no| D[DENY]
    C1 -->|yes| C2{Over per-request or daily cap?}
    C2 -->|yes| Q[ASK OWNER]
    C2 -->|no| C3{All payees trusted?}
    C3 -->|no| Q
    C3 -->|yes| C4{Tries to change rules?}
    C4 -->|yes| D
    C4 -->|no| P[APPROVE and record spend]
```

## Architecture

```mermaid
flowchart LR
    OWN[Owner app] -->|signed rules| ENG[policy.Engine]
    AG[AI agents] --> ENG
    ENG -->|approve| PAY[Payment rails]
    ENG -->|ask| OWN
    ENG --> LED[(Spend ledger per agent per day)]
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (5 passed)
```

## Demo output

```text
approve    ops-bot    320 to aws                   within rules (320.00)
approve    ops-bot    480 to acme-supplies         within rules (480.00)
ask_owner  ops-bot    450 to acme-supplies         daily total would be 1250.00, cap 1200.00
ask_owner  ops-bot    40 to new-vendor-llc         payee not on trusted list: new-vendor-llc
ask_owner  travel-bot 1450 to united-airlines      1450.00 above per-request cap 900.00
deny       ops-bot    101 payments                 batch of 101 exceeds limit 100
deny       ops-bot    10 to aws                    agents cannot change spending rules
deny       rogue-bot  5 to aws                     agent not registered

Agent edited the rules file: rule set signature invalid: refusing to load
```

## What's in the repo

| File | What it does |
|---|---|
| `policy.py` | Rule signing, verification and the per-request check |
| `demo.py` | Eight agent requests and a tampered rules file |
| `tests/` | Tests for caps, velocity, payees, batch size, rule changes and tampering |

## What I inferred, and the limits

I inferred this from Versine's public description of standing rules, per-agent caps, trusted contacts and bulk payouts for agents. I don't know your rule model or signing scheme; HMAC stands in for whatever device-held key the owner uses, and no real money moves anywhere in this code.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
