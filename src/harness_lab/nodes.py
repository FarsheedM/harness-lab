"""Reusable node factories. A workflow = a few of these wired together.

Three kinds of node:
  agent node  -> the model thinks (plan, implement, review)
  code node   -> fixed steps (lint, test, git); the checks decide, not the model
  gate node   -> pause for a human (LangGraph interrupt)
"""

from __future__ import annotations

from langgraph.types import interrupt

from .config import settings
from .prompts import load_agent, render
from .runners import Runner

LOG_TAIL = 4000  # chars of failure output fed back to the model

MODELS = {"main": settings.main_model, "small": settings.small_model}


def agent_node(runner: Runner, agent: str, save_as: str | None = None,
               model: str | None = None):
    """Run Pi as the agent defined in prompts/agents/<agent>.md.

    The prompt = prompts/steering/*.md + the agent's template filled from the state.
    `model` overrides the agent file's `model: main|small`.
    """
    spec = load_agent(agent)

    async def node(state):
        prompt = render(spec, state)
        r = await runner.agent(prompt, model or MODELS.get(spec.model, spec.model))
        return {save_as: r.out[-LOG_TAIL:]} if save_as else {}

    return node


def check_node(runner: Runner, command: str, timeout: int = 900):
    """Run a fixed check. Pass -> check_log = "". Fail -> tail of the output."""

    async def node(state):
        r = await runner.sh(command, timeout=timeout)
        return {"check_log": "" if r.code == 0 else r.out[-LOG_TAIL:]}

    return node


def count_try(node):
    """Wrap a node so each run increments state['tries']."""

    async def wrapped(state):
        update = await node(state)
        return {**update, "tries": state.get("tries", 0) + 1}

    return wrapped


def gate_node(question: str):
    """Human approval. In evals (auto_approve=True) it passes straight through."""

    def node(state):
        if state.get("auto_approve"):
            return {"approved": True}
        answer = interrupt({"question": question, "plan": state.get("plan", "")})
        return {"approved": str(answer).strip().lower() in ("y", "yes", "approve")}

    return node
