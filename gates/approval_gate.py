"""Approval gate: human sign-off before irreversible actions.

Pattern distilled from governed enterprise agents (approval points in
the run, per-PR review): reads and drafts run freely; anything that
sends, spends, deletes or publishes stops and asks a human first.
Approval is per action and shows exactly what will happen -- a blanket
"yes to everything" is not approval.

Stdlib only. Copy this file into your project and adapt.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

# Actions that always need a human, whatever the caller claims.
ALWAYS_ASK = {"send", "spend", "delete", "publish", "deploy"}


class ApprovalDenied(Exception):
    """Raised when a human declines (or no approver is available)."""


@dataclass
class ApprovalGate:
    """Gate irreversible actions behind an approver callback.

    The approver receives (action_kind, description) and returns True
    to allow. Default approver asks on the terminal; swap in a chat
    button, a web form, or a queue in production. With no approver
    configured, gated actions are denied -- fail closed.

    Example:
        gate = ApprovalGate()  # terminal prompt
        gate.require("send", "Email invoice #42 to client@example.com")
    """

    approver: Callable[[str, str], bool] | None = None
    gated_kinds: set[str] = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.gated_kinds is None:
            self.gated_kinds = set(ALWAYS_ASK)

    def require(self, kind: str, description: str) -> None:
        """Raise ApprovalDenied unless this action may proceed."""
        if kind not in self.gated_kinds:
            return
        approver = self.approver or _terminal_approver
        if not approver(kind, description):
            raise ApprovalDenied(f"approval denied for {kind}: {description}")


def _terminal_approver(kind: str, description: str) -> bool:
    try:
        answer = input(f"[approval] {kind}: {description}\nAllow? [y/N] ")
    except EOFError:
        return False  # no human present -> deny
    return answer.strip().lower() in {"y", "yes"}
