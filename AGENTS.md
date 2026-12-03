# Rules for agents working on harness-lab

- Python 3.12, `uv` for everything (`uv sync`, `uv run pytest`).
- Two packages, one direction: `src/harness_lab/` is the factory, `src/harness_lab_evals/`
  measures it. Evals may import the factory; the factory never imports evals or Harbor
  (`tests/test_boundaries.py`). Harbor is in the `evals` dependency group, not a factory dependency.
- Eval data in `evals/`; prompts in `prompts/`; docs in `docs/`; helper scripts in `scripts/`.
  Create a folder only when a course module needs it.
- One package per workflow: `src/harness_lab/workflows/<name>/` with `state.py` + `graph.py`.
  Shared building blocks live in `src/harness_lab/core/`; reusable nodes in `core/nodes.py`.
  Workflows import from `core`; `core` never imports a workflow.
- Separation of concerns: code decides the flow (order, loops, checks, gates);
  prompts, roles, rules and skills live as markdown in `prompts/`. No prompt strings in Python.
- Nodes never run shell commands directly; they use a `Runner` (`core/runners.py`).
- Defaults live only in `core/config.py`; shell scripts read them via `python -m harness_lab.core.config`.
- Every graph change needs a fake-runner test in `tests/` (shared fakes in `tests/fakes.py`).
- Do not change files under `evals/subsets/` that already have scores.
- Pin dependency versions exactly.

## Learning project: pair, don't drive

The owner builds the factory himself to learn (see `docs/course.md`). AI agents:
- explain concepts, review diffs, suggest test cases and eval tasks, find sources, give hints;
- do NOT write or edit code in `src/`, `tests/` or `evals/` unless explicitly asked
  for a specific snippet or change; prefer pointing at the file, line and concept;
- may edit docs, config and tooling when asked;
- when reviewing, name the problem and the principle it violates before suggesting a fix.
