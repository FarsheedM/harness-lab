"""Starting workflow (course M3):  plan -> implement -> check -(fail, capped)-> implement
                                              \\-(pass)-> approve -> done

Later course modules add nodes here (context, review, best-of-N, router) -- one change at a time,
measured with the eval harness (harness_lab_evals) each time.
"""

from __future__ import annotations

from langgraph.graph import END, START, StateGraph

from ...core.nodes import agent_node, check_node, count_try, gate_node
from ...core.runners import Runner
from .state import BugfixState

# Prompts live in prompts/agents/*.md, rules in prompts/steering/*.md.
# This file only decides the flow.


def build(runner: Runner, check_cmd: str, checkpointer=None, model: str | None = None):
    g = StateGraph(BugfixState)

    g.add_node("plan", agent_node(runner, "planner", save_as="plan", model=model))
    g.add_node("implement", count_try(agent_node(runner, "implementer", model=model)))
    g.add_node("check", check_node(runner, check_cmd))
    g.add_node("approve", gate_node("Checks passed. Approve the change?"))
    g.add_node("done", lambda s: {"outcome": "done" if s.get("approved") else "rejected"})
    g.add_node("gave_up", lambda s: {"outcome": "gave_up"})

    g.add_edge(START, "plan")
    g.add_edge("plan", "implement")
    g.add_edge("implement", "check")
    g.add_conditional_edges("check", _after_check, ["approve", "implement", "gave_up"])
    g.add_edge("approve", "done")
    g.add_edge("done", END)
    g.add_edge("gave_up", END)

    return g.compile(checkpointer=checkpointer)


def _after_check(state: BugfixState) -> str:
    if not state.get("check_log"):
        return "approve"
    if state.get("tries", 0) < state.get("max_tries", 3):
        return "implement"
    return "gave_up"
