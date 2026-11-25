"""Graph logic tests with a fake runner -- no model, no Docker."""

import asyncio

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from harness_lab.graphs import bugfix
from harness_lab.runners import Result


class FakeRunner:
    """Checks fail `fail_times` times, then pass. Records agent prompts."""

    def __init__(self, fail_times: int):
        self.fail_times = fail_times
        self.prompts: list[str] = []

    async def sh(self, command, env=None, timeout=None):
        if self.fail_times > 0:
            self.fail_times -= 1
            return Result(1, "FAILED test_x - AssertionError")
        return Result(0, "1 passed")

    async def agent(self, prompt, model):
        self.prompts.append(prompt)
        return Result(0, "1. do the thing")


def run(runner, **state):
    graph = bugfix.build(runner, check_cmd="pytest -q")
    return asyncio.run(graph.ainvoke({"task": "fix it", "tries": 0, "max_tries": 3,
                                      "auto_approve": True, **state}))


def test_passes_first_try():
    final = run(FakeRunner(fail_times=0))
    assert final["outcome"] == "done"
    assert final["tries"] == 1


def test_retries_with_error_then_passes():
    runner = FakeRunner(fail_times=2)
    final = run(runner)
    assert final["outcome"] == "done"
    assert final["tries"] == 3
    # the failure output is fed back into the next implement prompt
    assert "AssertionError" in runner.prompts[-1]


def test_gives_up_at_cap():
    final = run(FakeRunner(fail_times=99))
    assert final["outcome"] == "gave_up"
    assert final["tries"] == 3


def test_gate_pauses_and_resumes():
    graph = bugfix.build(FakeRunner(0), check_cmd="pytest -q", checkpointer=InMemorySaver())
    cfg = {"configurable": {"thread_id": "t1"}}

    async def go():
        first = await graph.ainvoke({"task": "fix it", "tries": 0, "max_tries": 3,
                                     "auto_approve": False}, cfg)
        assert "__interrupt__" in first          # stopped at the gate
        return await graph.ainvoke(Command(resume="yes"), cfg)

    final = asyncio.run(go())
    assert final["outcome"] == "done"
