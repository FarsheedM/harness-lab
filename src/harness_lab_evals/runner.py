"""Runner for Harbor task containers. Implements harness_lab.core.runners.Runner."""

from __future__ import annotations

from harness_lab.core.runners import Result

# Pi in non-interactive mode; the prompt comes from stdin via $HL_PROMPT
# (keeps it out of argv and avoids shell quoting problems).
# PI_CODING_AGENT_DIR points Pi at our models.json (see harbor_agent.py), whose apiKey
# is "$LOCAL_KEY": the key comes from the exec env and is never written to a file.
PI_CMD = (
    '. ~/.nvm/nvm.sh 2>/dev/null; '
    'printf "%s" "$HL_PROMPT" | '
    'PI_CODING_AGENT_DIR=/tmp/hl-pi pi --print --provider local --model "$HL_MODEL"'
)


class HarborRunner:
    """Runs inside a Harbor task container through BaseEnvironment.exec()."""

    def __init__(self, environment, cwd: str = "/app", agent_timeout: int = 1800,
                 api_key: str = "dummy"):
        self.env = environment
        self.cwd = cwd
        self.agent_timeout = agent_timeout
        self.api_key = api_key

    async def sh(self, command, env=None, timeout=None):
        r = await self.env.exec(command, cwd=self.cwd, env=env, timeout_sec=timeout)
        return Result(r.return_code, (r.stdout or "") + (r.stderr or ""))

    async def agent(self, prompt, model):
        return await self.sh(PI_CMD, env={"HL_PROMPT": prompt, "HL_MODEL": model,
                                          "LOCAL_KEY": self.api_key},
                             timeout=self.agent_timeout)
