"""Tests for the four gates. Run: python3 -m unittest discover tests"""

import sys
import tempfile
import unittest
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


class BudgetGateTest(unittest.TestCase):
    def test_charge_within_cap(self):
        gate = BudgetGate(cap_usd=1.0)
        gate.charge(0.4, "llm")
        self.assertAlmostEqual(gate.remaining(), 0.6)

    def test_charge_over_cap_raises_before_spending(self):
        gate = BudgetGate(cap_usd=1.0)
        gate.charge(0.9)
        with self.assertRaises(BudgetExceeded):
            gate.charge(0.2)
        self.assertAlmostEqual(gate.spent_usd, 0.9)  # unchanged


class WhitelistGateTest(unittest.TestCase):
    def test_deny_by_default(self):
        gate = WhitelistGate(tools={"read_file"})
        gate.check_tool("read_file")
        with self.assertRaises(NotWhitelisted):
            gate.check_tool("send_email")

    def test_command_match_is_exact(self):
        gate = WhitelistGate(commands={"git status"})
        gate.check_command("git  status")  # whitespace normalized
        with self.assertRaises(NotWhitelisted):
            gate.check_command("git push")

    def test_host_check(self):
        gate = WhitelistGate(hosts={"api.example.com"})
        gate.check_url("https://api.example.com/v1")
        with self.assertRaises(NotWhitelisted):
            gate.check_url("https://api.example.com.evil.test/v1")


class ApprovalGateTest(unittest.TestCase):
    def test_irreversible_kinds_ask(self):
        gate = ApprovalGate(approver=lambda kind, desc: False)
        gate.require("read", "read a file")  # free, no ask
        with self.assertRaises(ApprovalDenied):
            gate.require("send", "email a client")

    def test_approved_action_passes(self):
        gate = ApprovalGate(approver=lambda kind, desc: True)
        gate.require("delete", "delete temp files")


class AuditLogTest(unittest.TestCase):
    def test_append_and_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = AuditLog(Path(tmp) / "audit.jsonl")
            log.record("action", tool="read_file")
            log.record("gate_refusal", gate="budget")
            entries = log.read_all()
            self.assertEqual(len(entries), 2)
            self.assertEqual(entries[1]["event"], "gate_refusal")


if __name__ == "__main__":
    unittest.main()
