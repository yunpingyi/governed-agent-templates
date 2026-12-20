"""Whitelist gate: deny-by-default allowlists for tools, commands, hosts.

Pattern distilled from governed enterprise agents (admin-set allowlists
for models, tools, commands and MCP servers): an agent may only touch
what was approved in advance. Anything not on the list is refused, and
the refusal is explicit so it can be logged and reviewed.

Stdlib only. Copy this file into your project and adapt.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from urllib.parse import urlparse


class NotWhitelisted(Exception):
    """Raised when an action targets something outside the allowlist."""


@dataclass
class WhitelistGate:
    """Allowlist check for tool names, shell commands and URL hosts.

    Example:
        gate = WhitelistGate(
            tools={"read_file", "search"},
            commands={"git status", "pytest"},
            hosts={"api.example.com"},
        )
        gate.check_tool("read_file")        # ok
        gate.check_tool("send_email")       # raises NotWhitelisted
        gate.check_url("https://evil.test") # raises NotWhitelisted
    """

    tools: set[str] = field(default_factory=set)
    commands: set[str] = field(default_factory=set)
    hosts: set[str] = field(default_factory=set)

    def check_tool(self, name: str) -> None:
        if name not in self.tools:
            raise NotWhitelisted(f"tool not whitelisted: {name!r}")

    def check_command(self, command: str) -> None:
        # Match on the full command string, not just the binary name:
        # "git status" being allowed must not imply "git push" is.
        normalized = " ".join(command.split())
        if normalized not in self.commands:
            raise NotWhitelisted(f"command not whitelisted: {command!r}")

    def check_url(self, url: str) -> None:
        host = urlparse(url).hostname or ""
        if host not in self.hosts:
            raise NotWhitelisted(f"host not whitelisted: {host!r} (url: {url!r})")
