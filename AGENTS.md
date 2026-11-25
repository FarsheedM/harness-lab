# Rules for agents working on harness-lab

- Python 3.12, `uv` for everything (`uv sync`, `uv run pytest`).
- Graph logic lives in `src/harness_lab/graphs/`; reusable nodes in `nodes.py`.
- Separation of concerns: code decides the flow (order, loops, checks, gates);
  prompts, roles, rules and skills live as markdown in `factory/`. No prompt strings in Python.
- Nodes never run shell commands directly; they use a `Runner` (`runners.py`).
- Every graph change needs a fake-runner test in `tests/`.
- Do not change files under `evals/subsets/` that already have scores.
- Pin dependency versions exactly.
