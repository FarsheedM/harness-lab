"""Run a LangGraph workflow as a Harbor "external" agent.

The graph runs here (host). Every node acts inside the task container via
environment.exec(): code nodes run checks, agent nodes run Pi in the container,
and Pi talks to the remote OpenAI-compatible model server (settings.base_url).

  evals/run.sh harness_lab_evals.harbor_agent:LangGraphHarness -d terminal-bench-sample@2.0 --ak check_cmd="true"
  evals/run.sh harness_lab_evals.harbor_agent:LangGraphHarness -d swe-bench/swe-bench-verified \
    $(sed 's/^/-i /' evals/subsets/swebench-30.txt) -k 3
"""

from __future__ import annotations

import json

from harbor.agents.base import BaseAgent
from harbor.agents.installed.node_install import nvm_node_install_snippet
from harbor.environments.base import BaseEnvironment
from harbor.models.agent.context import AgentContext

from harness_lab.core.config import settings
from harness_lab.core.prompts import skills_dir
from harness_lab.workflows import bugfix

from .runner import HarborRunner

PI_PACKAGE = "@earendil-works/pi-coding-agent"


class LangGraphHarness(BaseAgent):
    def __init__(self, *args, check_cmd: str = "python -m pytest -q", max_tries: int = 3,
                 workdir: str = "/app", **kwargs):
        super().__init__(*args, **kwargs)
        self.check_cmd = check_cmd
        self.max_tries = int(max_tries)
        self.workdir = workdir

    @staticmethod
    def name() -> str:
        return "langgraph-harness"

    def version(self) -> str | None:
        return "0.1.0"

    async def setup(self, environment: BaseEnvironment) -> None:
        # 1. Node + Pi inside the container (needs curl and a glibc image).
        await environment.exec(
            f"{nvm_node_install_snippet()} && "
            f"npm install -g --ignore-scripts {PI_PACKAGE}@{settings.pi_version} && pi --version",
            timeout_sec=900,
        )
        # 2. Point Pi at the remote model server (same models.json shape Harbor's Pi agent
        #    writes). apiKey is an env reference; HarborRunner passes LOCAL_KEY per call.
        model_ids = dict.fromkeys([settings.main_model, settings.small_model])
        models = {
            "providers": {
                "local": {
                    "baseUrl": settings.base_url,
                    "apiKey": f"${settings.api_key_env}",
                    "api": "openai-completions",
                    "models": [{"id": m} for m in model_ids],
                }
            }
        }
        blob = json.dumps(models).replace("'", "'\\''")
        await environment.exec(
            f"mkdir -p /tmp/hl-pi && printf '%s' '{blob}' > /tmp/hl-pi/models.json"
        )
        # 3. prompts/skills -> Pi's skills dir (same place Harbor's Pi agent uses).
        if any(skills_dir().iterdir()):
            await environment.exec("mkdir -p $HOME/.agents/skills")
            await environment.upload_dir(skills_dir(), "/tmp/hl-skills")
            await environment.exec("cp -r /tmp/hl-skills/* $HOME/.agents/skills/")

    async def run(self, instruction: str, environment: BaseEnvironment,
                  context: AgentContext) -> None:
        runner = HarborRunner(environment, cwd=self.workdir, api_key=settings.api_key())
        graph = bugfix.build(runner, check_cmd=self.check_cmd)
        final = await graph.ainvoke({
            "task": instruction,
            "tries": 0,
            "max_tries": self.max_tries,
            "auto_approve": True,   # no human during evals
        })
        # Harbor's verifier decides the reward; this is just for the logs.
        self.logger.info("graph outcome=%s tries=%s", final.get("outcome"), final.get("tries"))
