"""All four gates around one mock agent loop. No API key needed.

Run:  python3 examples/governed_runner.py

The mock agent tries five actions. Watch which ones the gates stop:
  1. read a file            -> allowed (whitelisted, free)
  2. call an LLM            -> allowed, charged against the budget
  3. email a client         -> not whitelisted tool, refused
  4. publish a post         -> needs human approval (auto-denied here)
  5. one more big LLM call  -> would break the budget cap, refused

Every outcome lands in the audit log, including refusals.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from gates import (  # noqa: E402
    ApprovalDenied,
    ApprovalGate,
    AuditLog,
    BudgetExceeded,
    BudgetGate,
    NotWhitelisted,
    WhitelistGate,
)


def main() -> None:
    budget = BudgetGate(cap_usd=1.00)
    whitelist = WhitelistGate(tools={"read_file", "llm_call", "publish_post"})
    # Demo approver denies everything; in production this is a human.
    approval = ApprovalGate(approver=lambda kind, desc: False)
    audit = AuditLog(Path(__file__).with_name("demo-audit.jsonl"))

    actions = [
        ("read_file", "read", 0.00, "Read config.yaml"),
        ("llm_call", "draft", 0.40, "Draft a reply with the LLM"),
        ("send_email", "send", 0.00, "Email the client directly"),
        ("publish_post", "publish", 0.00, "Publish the draft publicly"),
        ("llm_call", "draft", 0.80, "One more large LLM call"),
    ]

    for tool, kind, cost, description in actions:
        try:
            whitelist.check_tool(tool)
            approval.require(kind, description)
            budget.charge(cost, label=tool)
        except (NotWhitelisted, ApprovalDenied, BudgetExceeded) as exc:
            print(f"REFUSED  {description}: {exc}")
            audit.record("gate_refusal", tool=tool, reason=str(exc))
        else:
            print(f"OK       {description} (cost ${cost:.2f})")
            audit.record("action", tool=tool, cost_usd=cost)

    print("\nBudget:", budget.summary())
    print(f"Audit log: {audit.path} ({len(audit.read_all())} entries)")


if __name__ == "__main__":
    main()
