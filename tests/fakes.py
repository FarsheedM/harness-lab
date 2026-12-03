"""Shared test doubles. No model, no Docker."""

from harness_lab.core.runners import Result


class FakeRunner:
    """Checks fail `fail_times` times, then pass. Records agent prompts."""

    def __init__(self, fail_times: int = 0):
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
