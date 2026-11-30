"""Shared workflow state. Every node reads it and returns a partial update."""

from typing import TypedDict


class BugfixState(TypedDict, total=False):
    task: str            # ticket / instruction text
    plan: str            # output of the plan node
    check_log: str       # "" = checks passed, else the tail of the failure output
    tries: int           # implement attempts so far
    max_tries: int       # retry cap for the implement -> check loop
    auto_approve: bool   # True in evals (no human), False in real use
    approved: bool
    outcome: str         # "done" | "rejected" | "gave_up"
