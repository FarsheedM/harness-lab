# harness-lab

A local software factory: **LangGraph** workflows, **Pi** as the worker agent, a **local Qwen**
model via llama.cpp, measured with **Harbor**. No cloud tokens.

```
Ticket ─► LangGraph workflow (src/harness_lab/graphs/)
            plan (agent) → implement (agent) → check (code) ─fail, capped─► implement
                                                   └─pass─► approve (gate) → done
Harbor ─► runs the graph as a custom agent on benchmark tasks and your own tickets
```

## Two layers

| Layer | Where | Decides | Change it to… |
|---|---|---|---|
| Code | `src/harness_lab/` | what **must** happen: order, loops, retry caps, checks, gates | change the flow |
| Markdown | `factory/` | how the model **should** work: rules, roles, prompts, skills | run a prompt experiment |

No prompt text lives in Python. Weak local models follow markdown less reliably than
frontier models, so anything that must happen (tests, retry cap, approval) stays in code.
Details: `factory/README.md`.

## Layout

| Path | What |
|---|---|
| `serve/serve.sh` | start llama-server (`main` = Flash-Next :8080, `small` = 27B :8081) |
| `factory/README.md` | how the markdown layer is loaded |
| `factory/steering/` | markdown: rules prepended to every agent call |
| `factory/agents/` | markdown: one file per role (planner, implementer) = prompt + model |
| `factory/skills/` | markdown: Pi skills, copied into the container |
| `src/harness_lab/prompts.py` | loads the `factory/` files |
| `src/harness_lab/nodes.py` | node factories: agent, check (code), gate |
| `src/harness_lab/runners.py` | where commands run: Harbor container, local dir, fake |
| `src/harness_lab/graphs/bugfix.py` | first workflow |
| `src/harness_lab/harbor_agent.py` | `LangGraphHarness` – the graph as a Harbor agent |
| `evals/run.sh` | Harbor wrapper with local-model flags |
| `evals/subsets/` | fixed task lists (tuning + frozen holdout) |
| `evals/results.md` | experiment log |
| `tasks/` | your own Harbor tasks (one ticket = one folder) |
| `kb/` | knowledge bases (Phase 6) |
| `docs/phases.md` | learning path (phases 0–12): per phase goal, reading, steps, done-check |
| `docs/stack.md` | stack choices, alternatives, industry references, risks |

## Setup

```bash
brew install llama.cpp uv
cd /Users/farsheed/proj/harness-lab
uv sync
cp .env.example .env
uv run pytest                      # graph + markdown layer, no model needed
```

## Phase 0 – model server

```bash
serve/serve.sh main                # terminal 1 (first run downloads the GGUF)
curl -s http://127.0.0.1:8080/v1/models
```

## Phase 1 – baseline

```bash
# check the example task itself (reference solution must score 1)
uv run harbor run -p tasks/example-ticket -a oracle

# smoke test: Pi + local Qwen
evals/run.sh pi -d terminal-bench-sample@2.0

# baseline on a fixed subset, 3 attempts each
evals/run.sh pi -d swebench-verified@1.0 $(sed 's/^/-i /' evals/subsets/swebench-30.txt) -k 3

uv run harbor view jobs -p 8090    # browse results (8080 is the model server)
```

## Phase 3 – your graph

```bash
evals/run.sh harness_lab.harbor_agent:LangGraphHarness -p tasks/
evals/run.sh harness_lab.harbor_agent:LangGraphHarness -p tasks/ --ak check_cmd="python -m pytest -q"
```

## Prompt experiment (any phase)

```bash
# 1. edit one thing in factory/ (e.g. factory/agents/implementer.md)
# 2. rerun the same subset, same attempts
evals/run.sh harness_lab.harbor_agent:LangGraphHarness -d swebench-verified@1.0 \
  $(sed 's/^/-i /' evals/subsets/swebench-30.txt) -k 3
# 3. add a row to evals/results.md; keep the edit only if the score goes up
```
