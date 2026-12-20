"""Budget gate: a hard spend cap for agent runs.

Pattern distilled from governed enterprise agents (per-agent approved
budgets, team spend limits): the agent does not get an open tab. Every
metered action charges against a cap, and the run stops *before* the
action that would break it -- not after the invoice arrives.

Stdlib only. Copy this file into your project and adapt.
"""

from __future__ import annotations

from dataclasses import dataclass, field


class BudgetExceeded(Exception):
    """Raised when a charge would exceed the approved cap."""


@dataclass
class BudgetGate:
    """Track spend for one agent run against a hard cap.

    Example:
        gate = BudgetGate(cap_usd=5.00, warn_at=0.8)
        gate.charge(0.42, label="llm call")
        gate.charge(4.90, label="llm call")   # raises BudgetExceeded
    """

    cap_usd: float
    warn_at: float = 0.8  # fraction of cap that triggers a warning
    spent_usd: float = 0.0
    charges: list[tuple[str, float]] = field(default_factory=list)

    def remaining(self) -> float:
        return max(0.0, self.cap_usd - self.spent_usd)

    def charge(self, amount_usd: float, label: str = "") -> None:
        """Charge an action. Raises before overspending, never after."""
        if amount_usd < 0:
            raise ValueError("charge amount must be >= 0")
        if self.spent_usd + amount_usd > self.cap_usd:
            raise BudgetExceeded(
                f"charge of ${amount_usd:.4f} ({label or 'unlabeled'}) would "
                f"exceed cap ${self.cap_usd:.2f} "
                f"(spent ${self.spent_usd:.4f}, remaining ${self.remaining():.4f})"
            )
        self.spent_usd += amount_usd
        self.charges.append((label, amount_usd))

    def near_limit(self) -> bool:
        """True once spend crosses the warning fraction of the cap."""
        return self.cap_usd > 0 and self.spent_usd >= self.cap_usd * self.warn_at

    def summary(self) -> dict:
        return {
            "cap_usd": self.cap_usd,
            "spent_usd": round(self.spent_usd, 6),
            "remaining_usd": round(self.remaining(), 6),
            "charges": len(self.charges),
        }
