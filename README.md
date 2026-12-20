# Governed Agent Templates

Small, copy-paste governance gates for AI agents: the layer that makes
an agent safe to run near real money, real accounts and real customers.

Enterprise agent products sell this layer, not raw intelligence --
admin-set allowlists, per-agent approved budgets, human approval
points and audit trails. These templates distill those patterns into
four stdlib-only Python files you can drop into any agent loop.

## The four gates

| Gate | File | What it stops |
| --- | --- | --- |
| Budget | `gates/budget_gate.py` | Runaway spend. Charges every metered action against a hard cap and refuses *before* the action that would break it. |
| Whitelist | `gates/whitelist_gate.py` | Scope creep. Deny-by-default allowlists for tools, exact shell commands and URL hosts. |
| Approval | `gates/approval_gate.py` | Irreversible actions. Sends, spends, deletes, publishes and deploys stop for human sign-off; no approver means denied. |
| Audit | `gates/audit_log.py` | Unaccountable runs. Append-only JSONL record of every action and every refusal. |

## Quick start

```bash
python3 examples/governed_runner.py   # mock agent, no API key needed
python3 -m unittest discover tests    # 8 tests
```

The demo agent tries five actions; three get refused by three
different gates, and every outcome lands in the audit log.

## Using a gate in your own loop

```python
from gates import BudgetGate, WhitelistGate, ApprovalGate, AuditLog

budget = BudgetGate(cap_usd=5.00)
whitelist = WhitelistGate(tools={"read_file", "llm_call"},
                          hosts={"api.example.com"})
approval = ApprovalGate()  # terminal prompt; swap in your own approver
audit = AuditLog("agent-audit.jsonl")

whitelist.check_tool("llm_call")          # raises if not approved
approval.require("send", "Email client")  # raises unless a human says yes
budget.charge(0.42, label="llm_call")     # raises before overspending
audit.record("action", tool="llm_call", cost_usd=0.42)
```

## Design rules

- **Fail closed.** No approver, no whitelist entry, no budget left --
  the action does not run.
- **Refuse before, not after.** A budget check that fires after the
  API call is a receipt, not a gate.
- **Exact matches.** `"git status"` on the allowlist does not imply
  `"git push"`. Host checks parse the URL instead of substring-matching.
- **Log refusals too.** The audit trail of what the agent *tried* is
  often more valuable than what it did.
- **No dependencies.** Pure standard library, so the templates survive
  being copied into any project.

## Background

Patterns observed in governed enterprise agent products (allowlist +
approval + spend-cap + audit designs) and in running approval-gated
agent pipelines in practice. Not affiliated with any vendor mentioned
in research notes; the code here is an independent minimal
implementation.

## License

MIT
