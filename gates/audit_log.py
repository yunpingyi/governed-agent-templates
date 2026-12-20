"""Audit log: an append-only record of everything the agent did.

Pattern distilled from governed enterprise agents (audit trails,
per-agent accountability): if an agent acted, there is a line in the
log saying when, what, at what cost, and whether a gate refused it.
Append-only JSONL -- no database, no dependencies, easy to grep.

Stdlib only. Copy this file into your project and adapt.
"""

from __future__ import annotations

import json
import time
from pathlib import Path


class AuditLog:
    """Append one JSON object per line to a log file.

    Example:
        log = AuditLog("agent-audit.jsonl")
        log.record("tool_call", tool="read_file", cost_usd=0.0)
        log.record("gate_refusal", gate="budget", reason="cap exceeded")
    """

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def record(self, event: str, **fields: object) -> dict:
        entry = {"ts": round(time.time(), 3), "event": event, **fields}
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return entry

    def read_all(self) -> list[dict]:
        if not self.path.exists():
            return []
        return [
            json.loads(line)
            for line in self.path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
