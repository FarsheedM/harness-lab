"""Where commands run. Nodes only talk to a Runner, so the same graph works
inside a Harbor container, in a local worktree, or against a fake in tests."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Protocol

# Pi in non-interactive mode; the prompt comes from stdin via $HL_PROMPT
# (keeps it out of argv and avoids shell quoting problems).
# PI_CODING_AGENT_DIR points Pi at our models.json (see harbor_agent.py).
PI_CMD = (
    '. ~/.nvm/nvm.sh 2>/dev/null; '
    'printf "%s" "$HL_PROMPT" | '
    'PI_CODING_AGENT_DIR=/tmp/hl-pi pi --print --provider local --model "$HL_MODEL"'
)


@dataclass
class Result:
    code: int
    out: str


class Runner(Protocol):
    async def sh(self, command: str, env: dict[str, str] | None = None,
                 timeout: int | None = None) -> Result: ...

    async def agent(self, prompt: str, model: str) -> Result: ...


class LocalRunner:
    """Runs in a local directory (e.g. a git worktree). Pi must be installed on the host
    and configured for the local model."""

    def __init__(self, workdir: str, pi_cmd: str = 'printf "%s" "$HL_PROMPT" | pi --print --model "$HL_MODEL"'):
        self.workdir = workdir
        self.pi_cmd = pi_cmd

    async def sh(self, command, env=None, timeout=None):
        import os
        proc = await asyncio.create_subprocess_shell(
            command, cwd=self.workdir, env={**os.environ, **(env or {})},
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT,
        )
        out, _ = await asyncio.wait_for(proc.communicate(), timeout)
        return Result(proc.returncode or 0, out.decode(errors="replace"))

    async def agent(self, prompt, model):
        return await self.sh(self.pi_cmd, env={"HL_PROMPT": prompt, "HL_MODEL": model})


class HarborRunner:
    """Runs inside a Harbor task container through BaseEnvironment.exec()."""

    def __init__(self, environment, cwd: str = "/app", agent_timeout: int = 1800):
        self.env = environment
        self.cwd = cwd
        self.agent_timeout = agent_timeout

    async def sh(self, command, env=None, timeout=None):
        r = await self.env.exec(command, cwd=self.cwd, env=env, timeout_sec=timeout)
        return Result(r.return_code, (r.stdout or "") + (r.stderr or ""))

    async def agent(self, prompt, model):
        return await self.sh(PI_CMD, env={"HL_PROMPT": prompt, "HL_MODEL": model},
                             timeout=self.agent_timeout)
