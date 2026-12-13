"""Clean-room sandbox port.

Independent of GCPU. Implementations may use host processes, microVMs,
or (later) a real GPU-resident runtime. The port is the only contract
the orchestrator depends on.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class SandboxResult:
    ok: bool
    output: str
    exit_code: int
    elapsed_ms: float
    evidence: str = ""


class Sandbox(Protocol):
    def create(self, task_id: str) -> str:
        """Create an isolated workspace; return its path or handle."""

    def fork(self, workspace: str) -> str:
        """Copy-on-write style fork; return new workspace handle."""

    def run(self, workspace: str, command: list[str], timeout_s: float = 30.0) -> SandboxResult:
        """Run a restricted command inside the workspace."""

    def destroy(self, workspace: str) -> None:
        """Tear down the workspace."""
