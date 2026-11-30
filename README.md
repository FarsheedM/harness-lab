# harness-lab

A local software factory you build yourself on **LangGraph**, module by module and eval first
(`docs/course.md`). **Pi** is the reference worker, next to a worker agent you build yourself.
A **self-hosted Qwen** model sits behind an OpenAI-compatible endpoint in your LAN, and
everything is measured with **Harbor**. No cloud tokens.

```
this machine                                       model server (LAN)
  LangGraph + Harbor + Docker ── Pi (in container) ──► http://$HL_LLM_HOST:$HL_LLM_PORT/v1
```

The model is not served from this machine. Harness, Pi, Harbor and the task containers run
here; they only need the endpoint's address and model names (`.env`).

```
Ticket ─► LangGraph workflow (src/harness_lab/workflows/)
            plan (agent) → implement (agent) → check (code) ─fail, capped─► implement
                                                   └─pass─► approve (gate) → done
Harbor ─► runs the workflow as a custom agent on benchmark tasks and your own tickets
```

## Layout

The factory and its evaluation are separate. Two packages, one dependency direction:
`harness_lab_evals → harness_lab`, never the reverse (`tests/test_boundaries.py` enforces it).
Python code lives in `src/`, eval data in `evals/`, prompts in `prompts/`, docs in `docs/`.
A folder is created only when a course module needs it.

```
src/harness_lab/            THE FACTORY (no Harbor, no eval code)
  config.py                 settings from env; the only place with defaults
  runners.py                Runner protocol + LocalRunner (where commands run)
  prompts.py                loads prompts/
  nodes.py                  node factories: agent, check (code), gate
  workflows/bugfix/         one package per workflow: state.py + graph.py
src/harness_lab_evals/      THE EVAL HARNESS (measures the factory)
  harbor_agent.py           LangGraphHarness: a workflow as a Harbor agent
  runner.py                 HarborRunner: Runner inside a Harbor task container
  (score.py, trajectory.py  you write these in M1/M2)
prompts/                    markdown layer: steering/, agents/, skills/  (see prompts/README.md)
tests/                      fakes.py, test_prompts.py, test_boundaries.py, workflows/
evals/                      eval data
  run.sh                    Harbor wrapper with the model-endpoint flags
  tasks/                    your own Harbor tasks (one ticket = one folder)
  subsets/                  fixed task lists: tuning, frozen holdout, smoke
  results.md                experiment log
scripts/check-endpoint.sh   checks the model endpoint from this host and from inside Docker
docs/
  course.md                 the course (M0–M14), eval-driven
  stack.md                  stack choices, small-model candidates, risks
  decisions/                one record per kept control (000-template.md)
```

## Two layers

| Layer | Where | Decides | Change it to… |
|---|---|---|---|
| Code | `src/harness_lab/` | what **must** happen: order, loops, retry caps, checks, gates | change the flow |
| Markdown | `prompts/` | how the model **should** work: rules, roles, skills | run a prompt experiment |

No prompt text lives in Python. Anything that must happen (tests, retry cap, approval)
stays in code.

## Setup

```bash
brew install uv
cd /Users/farsheed/proj/harness-lab
uv sync
cp .env.example .env               # set host, port, model names, key
uv run pytest                      # workflow + markdown layer, no model needed
```

## Configuration (`.env`)

| Variable | Default | What |
|---|---|---|
| `HL_LLM_HOST` | `192.168.0.30` | LAN address of the model server (reachable from Docker too) |
| `HL_LLM_PORT` | `8080` | port of the OpenAI-compatible API |
| `HL_BASE_URL` | `http://$HL_LLM_HOST:$HL_LLM_PORT/v1` | optional full override |
| `HL_MAIN_MODEL` | `qwen3.8-flash-next` | model id for `model: main` agents |
| `HL_SMALL_MODEL` | = `HL_MAIN_MODEL` | model id for `model: small` agents |
| `LOCAL_KEY` | `dummy` | API key of the endpoint |
| `HL_PROMPTS_DIR` | `prompts/` | optional other prompt set |

Model ids must match what the server lists at `/v1/models`. The endpoint is exposed to
the LAN: give the server an API key (and set `LOCAL_KEY`) or firewall it to this machine.

## M0 – setup

```bash
scripts/check-endpoint.sh                              # /models, one chat call, Docker reachability
uv run harbor run -p evals/tasks/example-ticket -a oracle   # the task itself must score 1
evals/run.sh pi -p evals/tasks/example-ticket          # Pi + the remote endpoint
```

## M1 – baseline

```bash
# smoke test
evals/run.sh pi -d terminal-bench/terminal-bench-2 $(sed 's/^/-i /' evals/subsets/tb-sample.txt)

# baseline on the tuning subset, 3 attempts each
evals/run.sh pi -d swe-bench/swe-bench-verified $(sed 's/^/-i /' evals/subsets/swebench-30.txt) -k 3

uv run harbor view jobs -p 8090    # browse results
```

## M3 – the starting workflow

```bash
evals/run.sh harness_lab_evals.harbor_agent:LangGraphHarness -p evals/tasks/
evals/run.sh harness_lab_evals.harbor_agent:LangGraphHarness -p evals/tasks/ --ak check_cmd="python -m pytest -q"
```

## Prompt experiment (any module)

```bash
# 1. edit one thing in prompts/ (e.g. prompts/agents/implementer.md)
# 2. rerun the same subset, same attempts
evals/run.sh harness_lab_evals.harbor_agent:LangGraphHarness -d swe-bench/swe-bench-verified \
  $(sed 's/^/-i /' evals/subsets/swebench-30.txt) -k 3
# 3. add a row to evals/results.md; keep the edit only if the score goes up
```
