"""Where commands run. Nodes only talk to a Runner, so the same graph works in a local
worktree, inside an eval container (harness_lab_evals.runner), or against a fake in tests."""

from __future__ import annotations

import asyncio
import os
from dataclasses import dataclass
from typing import Protocol


@dataclass
class Result:
    code: int
    out: str


class Runner(Protocol):
    async def sh(self, command: str, env: dict[str, str] | None = None,
                 timeout: int | None = None) -> Result: ...

    async def agent(self, prompt: str, model: str) -> Result: ...


class LocalRunner:
    """Runs in a local directory (e.g. a git worktree). Pi must be installed on this host
    and configured for the model endpoint (HL_BASE_URL)."""

    def __init__(self, workdir: str, pi_cmd: str = 'printf "%s" "$HL_PROMPT" | pi --print --model "$HL_MODEL"'):
        self.workdir = workdir
        self.pi_cmd = pi_cmd

    async def sh(self, command, env=None, timeout=None):
        proc = await asyncio.create_subprocess_shell(
            command, cwd=self.workdir, env={**os.environ, **(env or {})},
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT,
        )
        out, _ = await asyncio.wait_for(proc.communicate(), timeout)
        return Result(proc.returncode or 0, out.decode(errors="replace"))

    async def agent(self, prompt, model):
        return await self.sh(self.pi_cmd, env={"HL_PROMPT": prompt, "HL_MODEL": model})
