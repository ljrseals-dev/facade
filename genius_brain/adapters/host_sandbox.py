"""Clean-room host-side sandbox.

Uses ordinary filesystem isolation + subprocess. No CUDA, no GPU VFS,
no GCPU code. Suitable for local demos and for wiring genius-brain
escalation/provenance against a real execution surface.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import time
import uuid
from pathlib import Path

from genius_brain.ports.sandbox import SandboxResult

# Extremely small allow-list for the demo surface.
_ALLOWED = frozenset({"python", "python3", "echo", "cat", "ls", "true", "false"})


class HostSandbox:
    def __init__(self, root: str | Path | None = None) -> None:
        self._root = Path(root or (Path.cwd() / ".gb_workspaces")).resolve()
        self._root.mkdir(parents=True, exist_ok=True)

    def create(self, task_id: str) -> str:
        name = f"{task_id}-{uuid.uuid4().hex[:8]}"
        path = self._root / name
        path.mkdir(parents=True, exist_ok=False)
        (path / "README").write_text(f"workspace for {task_id}\n", encoding="utf-8")
        return str(path)

    def fork(self, workspace: str) -> str:
        src = Path(workspace).resolve()
        if not str(src).startswith(str(self._root)):
            raise PermissionError("workspace outside sandbox root")
        name = f"fork-{uuid.uuid4().hex[:8]}"
        dst = self._root / name
        # Prefer hardlinks where possible; fall back to full copy.
        try:
            shutil.copytree(src, dst, copy_function=os.link)
        except OSError:
            shutil.copytree(src, dst)
        return str(dst)

    def run(self, workspace: str, command: list[str], timeout_s: float = 30.0) -> SandboxResult:
        ws = Path(workspace).resolve()
        if not str(ws).startswith(str(self._root)):
            return SandboxResult(False, "", 126, 0.0, evidence="workspace outside root")
        if not command or command[0] not in _ALLOWED:
            return SandboxResult(False, "", 126, 0.0, evidence=f"command not allowed: {command[:1]}")
        # Reject absolute paths outside the workspace in args.
        for arg in command[1:]:
            if arg.startswith("/") and not arg.startswith(str(ws)):
                return SandboxResult(False, "", 126, 0.0, evidence="absolute path outside workspace")
        t0 = time.perf_counter()
        try:
            proc = subprocess.run(
                command,
                cwd=str(ws),
                capture_output=True,
                text=True,
                timeout=timeout_s,
                env={"PATH": "/usr/bin:/bin", "HOME": str(ws)},
            )
            elapsed = (time.perf_counter() - t0) * 1000
            out = (proc.stdout or "") + (proc.stderr or "")
            return SandboxResult(proc.returncode == 0, out[:4000], proc.returncode, elapsed)
        except subprocess.TimeoutExpired:
            elapsed = (time.perf_counter() - t0) * 1000
            return SandboxResult(False, "", 124, elapsed, evidence="timeout")
        except Exception as exc:  # noqa: BLE001
            elapsed = (time.perf_counter() - t0) * 1000
            return SandboxResult(False, "", 1, elapsed, evidence=str(exc)[:200])

    def destroy(self, workspace: str) -> None:
        path = Path(workspace).resolve()
        if str(path).startswith(str(self._root)) and path.exists():
            shutil.rmtree(path, ignore_errors=True)
