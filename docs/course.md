# Course: build a software factory on LangGraph

Learning by doing, measured with Harbor's built-in datasets. LangGraph is the workflow engine.
You don't rebuild it, you learn to use it well. You write the factory code yourself: nodes,
workflows, the worker agent and checks. You never write eval tasks: every score comes from
datasets already in the Harbor registry. The starting point is the small bugfix graph in
`src/harness_lab/`.

At the end you can:
1. Design a factory workflow as a LangGraph graph of code nodes, agent nodes and gates, and
   add a new one in an afternoon.
2. Engineer the harness around a coding agent (tools, context, checks, feedback loops) and
   know which parts earn their place.
3. Run workflows durably: checkpoints, resume, human approval, replay.
4. Show with scores whether a change helped, and explain failures from traces.

Stack and model setup: `docs/stack.md`. Experiment log: `evals/results.md`.

---

## The eval sets

All built-in, all fixed. Commands are in the README.

| Set | Dataset | k | Use |
|---|---|---|---|
| `tb-sample.txt` | Terminal-Bench 2 | 5 | smoke test, after every change |
| `swebench-30.txt` | SWE-bench Verified | 3 | tuning set: compare changes, read failures |
| `swebench-holdout-20.txt` | SWE-bench Verified | 3 | frozen: run once at the end of each part, never tune on it |
| a second dataset (M12) | e.g. SWE-bench Pro | 3 | generalization check, never tuned on |

## The loop (every change)

```
1. Build     one change, with a fake-runner test first (no model needed)
2. Run       the same subset, same k
3. Compare   to the last kept row in evals/results.md
4. Decide    keep if better by more than the spread, else revert; log the row either way
```

Unit tests prove the code does what you meant. The eval row shows whether that helps the model.

---

## Principles

| # | Principle | Source |
|---|---|---|
| 1 | **Code owns the flow, agents work inside bounded nodes.** Sequencing, retries and acceptance live in the graph. | [Stripe Minions](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents), [Blueprint First](https://arxiv.org/pdf/2508.02721), [super-simple-software-factory](https://github.com/disler/super-simple-software-factory) |
| 2 | **Checks decide, not the model.** Scripts over prose rules; check errors should say how to fix. | [OpenAI](https://openai.com/index/harness-engineering/), [Marmelab 2026](https://marmelab.com/blog/2026/09/24/the-state-of-ai-harness-engineering-2026.html), [Thoughtworks](https://www.thoughtworks.com/insights/blog/architecture/engineering-the-harness-a-practical-pattern-for-reliable-coding-agents) |
| 3 | **Minimal harness.** Keep a control only if it measurably helps; remove it when it stops. | Marmelab 2026 |
| 4 | **Few tools, small context.** Tool count and context size are performance settings. Deterministic retrieval before embeddings. | [SWE-agent ACI](https://arxiv.org/abs/2405.15793), [Harness anatomy study](https://arxiv.org/html/2609.00006) |
| 5 | **Single agent first.** Add agents only when a score says so. | [NLAH ablation](https://arxiv.org/abs/2603.25723) |
| 6 | **Durable by default.** Persistent checkpointer, resumable runs, idempotent side effects. | [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence) |
| 7 | **Measure honestly.** k ≥ 3, one change at a time, never tune on the holdout, read transcripts before trusting a score. | [Anthropic evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), [Randomness in agentic evals](https://arxiv.org/html/2602.07150) |
| 8 | **Trace everything.** The trace is the unit of debugging. | Marmelab 2026 |

## Working rules

- Every module has the same sections: **Goal**, **Learn**, **Read**, **Build**, **Prove** and **Done when** (M0 only Goal, Build, Done when).
- **Prove** always means: fake-runner tests for the code, plus one eval row per change.
- Graph changes get a fake-runner test (`AGENTS.md`). Prompts and roles stay in `prompts/`.
- Every experiment gets a row in `evals/results.md`, negative results included.
- A kept control gets a short decision record in `docs/decisions/` (why, evidence, when to re-test).

## Overview

| # | Module | You build | Done when | ✓ |
|---|---|---|---|---|
| **A** | **The measuring stick** | | | |
| 0 | Setup | endpoint check, oracle run, Pi smoke test | everything green end to end | |
| 1 | Baseline | results-row script, baseline E000 | rerun lands within the spread | |
| 2 | Traces | per-node tracing, failure tags | ranked top-5 failure list | |
| **B** | **LangGraph and the first workflow** | | | |
| 3 | Own the starting graph | read, test, extend `workflows/bugfix/graph.py` | graph scored next to E000 | |
| 4 | Structured state and outputs | typed state, schema-validated agent output | no unparsed free text between nodes | |
| 5 | Durability and human gates | SQLite checkpointer, resume, approve CLI, replay | `kill -9` mid-run, resume, same result | |
| **C** | **Harness engineering inside the nodes** | | | |
| 6 | Hard checks | lint/type/test nodes, failure-tail feedback, retry settings | score ↑ vs M3 | |
| 7 | Context engineering | context node, steering, skills, repo map | fewer "wrong file" tags | |
| 8 | Your own worker agent | a ReAct-style LangGraph subgraph with your tools | scored next to Pi | |
| 9 | Tools and guards | worker tools, guards, sandbox policy | each tool/guard kept by score or removed | |
| **D** | **Workflow engineering** | | | |
| 10 | Workflow patterns | decomposition, `Send` fan-out, routing, escalation, reviewer | only measured winners kept | |
| 11 | Workflows as plug-ins | node library, subgraphs, registry, a second workflow | new workflow without touching others | |
| **E** | **The software factory** | | | |
| 12 | Generalization and regression gate | second dataset, holdout runs, CI smoke gate | scores on unseen tasks known | |
| 13 | Factory operations | intake, worktrees, MR output, audit, queue, LangGraph server | one real ticket end to end | |
| 14 | Gardening and self-improvement | ablation pass, lessons, improver workflow | an approved auto-found change beats the best | |

Rough time (evenings/weekends): A ≈ 1–2 weeks, B ≈ 3–4 weeks, C ≈ 5–6 weeks, D ≈ 4 weeks,
then E is continuous.

---

# Part A – The measuring stick

## M0 – Setup

**Goal.** Every moving part works before you measure anything.

**Build.**
1. `cp .env.example .env` and set `HL_LLM_HOST`, `HL_LLM_PORT`, `HL_MAIN_MODEL`, `HL_SMALL_MODEL` and `LOCAL_KEY`.
2. `scripts/check-endpoint.sh`: model ids listed, one chat call, endpoint reachable from Docker.
3. `uv run pytest`: the existing graph and prompt tests.
4. `uv run harbor run -d terminal-bench-sample@2.0 -a oracle` scores 1: the tasks are solvable in your Docker setup.
5. `evals/run.sh pi -d terminal-bench-sample@2.0`: Pi runs end to end against the remote model (the score doesn't matter yet; no infra errors does).

**Done when.** All five are green.

## M1 – Baseline

**Goal.** Know how good plain Pi is and how much scores wobble between identical runs.
Without the wobble (spread) you can't tell a real improvement from luck.

**Learn.**
- task = instruction + environment + verifier, and the oracle check
- pass@1, pass@k (can it ever?) and pass^k (does it every time?)
- spread, and the smallest improvement that counts
- tuning set vs frozen holdout, and contamination

**Read.**
- [Harbor docs](https://docs.harborframework.com): tasks, [verifier](https://docs.harborframework.com/tasks/verifier.md), [custom agents](https://docs.harborframework.com/agents/custom-agents.md)
- [Anthropic – Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- [On randomness in agentic evals](https://arxiv.org/html/2602.07150)

**Build.**
1. Read two downloaded tasks (`uv run harbor dataset download terminal-bench/terminal-bench-2 -o /tmp/hl_ds`): instruction, environment, verifier, reference solution.
2. Skim `evals/subsets/README.md` to see how the subsets were drawn.
3. `src/harness_lab_evals/score.py`: Harbor's job `result.json` already has rewards and pass@k. The script only turns one or more job dirs into a ready-to-paste `results.md` row (mean, pass@k, pass^k, spread across reruns, avg time and tokens, per difficulty stratum).
4. Baseline E000: `tb-sample` with `-k 5` and `swebench-30` with `-k 3`, then the same again for the spread.

**Prove.**
- Unit tests for `score.py` on small copied `result.json` files (all pass, all fail, flaky).
- Rows E000 and its rerun.

**Done when.** E000 is filled, the rerun lands within the spread, and you know the smallest
improvement that counts.

## M2 – Traces

**Goal.** See *why* runs fail. The failure list decides the order of Parts C and D.

**Learn.**
- spans: run → node → agent call / check
- LangGraph callbacks and streaming
- tagging failures into a small taxonomy

**Read.**
- [Langfuse self-hosting](https://langfuse.com/self-hosting) and its LangGraph integration
- [Hamel Husain – Your AI product needs evals](https://hamel.dev/blog/posts/evals/)

**Build.**
- `uv sync --extra tracing` and Langfuse running locally (Docker).
- One trace per graph run with one span per node. Agent nodes record the prompt, the output tail, duration and exit code.
- Read 20 failed runs from E000 and tag each one (wrong file, wrong plan, broken edit, test misread, loop, timeout, …). A table in `evals/results.md` is enough.

**Prove.** A fake-runner test that a graph run emits one span per node.

**Done when.** You have a ranked top-5 failure list with counts.

---

# Part B – LangGraph and the first workflow

## M3 – Own the starting graph

**Goal.** Understand every line of the starting graph, so you can change it safely.

**Learn.** LangGraph's `StateGraph`, state channels and reducers, nodes that return partial
updates, normal and conditional edges, super-steps, `compile()`, `invoke` / `stream`,
`recursion_limit`, `get_graph().draw_mermaid()`. Also the three node kinds in this repo
(agent, code, gate) and the `Runner` seam.

**Read.**
- [LangChain Academy – Intro to LangGraph](https://academy.langchain.com/courses/intro-to-langgraph)
- [Graph API overview](https://docs.langchain.com/oss/python/langgraph/graph-api)
- [Stripe Minions part 1](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents) and [part 2](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents-part-2)

**Build.**
1. Read `workflows/bugfix/` (state + graph), `core/nodes.py`, `core/runners.py`, `core/prompts.py`, `src/harness_lab_evals/harbor_agent.py`, then `prompts/`.
2. Add a `stream` mode to the Harbor agent that logs every node update.
3. Draw the graph with `draw_mermaid()` and compare it to your own sketch.

**Prove.**
- Tests that pin today's behavior: the retry prompt contains the failure tail, the cap is respected, the gate rejects "no".
- Eval rows: the graph on `tb-sample` (`-k 5`) and `swebench-30` (`-k 3`), with `--ak check_cmd="true"` for a pure graph-vs-Pi comparison.

**Done when.** You can draw the graph from memory, explain every edge, and its row sits next to E000.

## M4 – Structured state and outputs

**Goal.** Nodes pass typed data, not free text that can break silently.

**Learn.** typed state (TypedDict / Pydantic), reducers for lists and logs, input/output
schemas per graph, structured output (schema in the prompt, validation in code, one repair
retry), `Command` for update + route.

**Read.**
- [Graph API overview](https://docs.langchain.com/oss/python/langgraph/graph-api): state, reducers, `Command`
- [super-simple-software-factory](https://github.com/disler/super-simple-software-factory): typed envelopes between phases

**Build.**
- Planner output as a schema (files, steps, risks), validated in a code node, one repair attempt, then fail.
- A `history` reducer for node events.
- Typed `BugfixState`.

**Prove.**
- Fake-runner tests: valid plan, invalid → repaired, invalid twice → fails cleanly.
- An eval row against M3, plus the count of repaired and failed plans from the traces.

**Done when.** No node reads unparsed free text from another node, and the score is the same or better.

## M5 – Durability and human gates

**Goal.** A crash or restart doesn't lose the run or repeat side effects, and a run can wait for your approval.

**Learn.** checkpointers and `thread_id`, durability modes, `interrupt()` and
`Command(resume=…)`, state history and time travel, why nodes must be idempotent (a resumed
node re-runs from its start), tasks for side effects.

**Read.**
- [Persistence](https://docs.langchain.com/oss/python/langgraph/persistence) and [checkpointers](https://docs.langchain.com/oss/python/langgraph/checkpointers)
- [Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)

**Build.**
- `SqliteSaver` for local runs.
- `src/harness_lab/cli.py` (a `[project.scripts]` entry): `harness-lab run bugfix --repo … --ticket …`, `harness-lab approve <thread> yes|no`, `harness-lab history <thread>`.
- Idempotency keys for side-effect nodes.
- Replay one failed run from the checkpoint before `implement` with a changed prompt.

**Prove.** Fake-runner tests: crash in a node, resume, same final state; gate pause in one process, resume in another. No eval row needed: this module shouldn't change scores.

**Done when.** You can `kill -9` a real run and resume it, and replay a run from any node.

**Checkpoint.** End of Part B: run `swebench-holdout-20` once with the current best and log it.

---

# Part C – Harness engineering inside the nodes

Work through these in the order of your M2 failure list.

## M6 – Hard checks

**Goal.** The model can't stop at "done" while tests fail; it gets the failure back and retries.

**Learn.** deterministic checks as nodes (lint → type → test), feeding back only the failure
tail, error messages that say how to fix, retry caps vs LangGraph `RetryPolicy` (transport
errors) vs repair loops (model errors), fresh vs continued agent session on retry.

**Read.**
- [OpenAI – Harness engineering](https://openai.com/index/harness-engineering/)
- [Marmelab 2026](https://marmelab.com/blog/2026/09/24/the-state-of-ai-harness-engineering-2026.html): "scripts over rules"

**Build** (one change at a time):
1. run the task repo's own tests as the check (SWE-bench tasks have them)
2. lint/type checks before tests
3. `LOG_TAIL` and `max_tries` as settings in `core/config.py`
4. a switch between a fresh and a continued agent session on retry

**Prove.**
- Fake-runner tests: a passing check gives an empty log, a failing one gives the tail at the configured length, lint fails before tests run, the loop stops at `max_tries`.
- One eval row per change on `swebench-30`: tail short vs long, fresh vs continued, `max_tries` 1 / 3 / 5.

**Done when.** The score is clearly above M3, and each kept check has a decision record.

## M7 – Context engineering

**Goal.** The agent finds the right files and follows the repo's conventions.

**Learn.** the four moves (write, select, compress, isolate), AGENTS.md as a table of
contents, steering vs skills (progressive disclosure), a context node with deterministic
retrieval (ripgrep, tree-sitter repo map) before RAG, context rot, and why machine-written
context files have been measured to hurt.

**Read.**
- [Arize – context management in agent harnesses](https://arize.com/blog/context-management-in-agent-harnesses/)
- [Aider repo map](https://aider.chat/docs/repomap.html)
- [Context files study](https://arxiv.org/abs/2602.11988)

**Build** (one change at a time):
1. a shorter `prompts/steering/global.md`
2. a context code node: files named in the ticket, ripgrep hits and a repo map, passed into the templates
3. skills in `prompts/skills/` on vs off (`WITH_SKILLS=1`)

**Prove.**
- Fake-runner tests: the context node finds the files the ticket names, its output appears in the planner prompt, and it stays under a size budget.
- One eval row per change, with the "wrong file" tag count and tokens/task next to the score.

**Done when.** "Wrong file" failures drop at the same or lower tokens/task.

## M8 – Your own worker agent

**Goal.** Replace the Pi black box with a worker whose loop, tools and context you control and can trace.

**Learn.** the agent loop (model → tool calls → observations → stop), stop conditions and
budgets, tool errors as observations, message trimming, the agent as a LangGraph subgraph
(model node, tool node, conditional edge), `create_agent` vs your own subgraph.

**Read.**
- [mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent): read the whole loop
- [Anthropic – Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)
- [Subgraphs](https://docs.langchain.com/oss/python/langgraph/use-subgraphs)

**Build.**
- `src/harness_lab/worker/`: a subgraph with its own message state, an OpenAI-compatible chat model on `config.settings`, one `bash` tool through the `Runner`, a step budget and a typed result.
- The worker as a config choice for agent nodes: `pi` or `own`.

**Prove.**
- Tests with a scripted fake model: it stops at the budget, a tool error is fed back, a malformed tool call is reported to the model.
- Eval rows: the same workflow with `pi` vs `own`, on `tb-sample` and `swebench-30`.

**Done when.** Your worker is scored next to Pi and you can explain the gap from traces.

## M9 – Tools and guards

**Goal.** Give your worker a small set of good tools and stop it from doing damage.

**Learn.** the agent-computer interface (ACI), edit formats, output truncation, tool count as
a performance setting, least privilege per role (planner = read-only), pre-tool guards and
verify-on-stop, sandbox policy (container, network allowlist, no secrets in prompts).

**Read.**
- [SWE-agent paper](https://arxiv.org/abs/2405.15793)
- [Vercel – build an agent harness](https://vercel.com/academy/build-ai-agent-harness)

**Build.**
- Tools: `read_file(path, offset, limit)`, `search(pattern)`, `edit(path, old, new)` (fails on a missing or non-unique match and says how to fix the call), `bash`.
- Role tool sets.
- A guard layer before the tool node: a destructive-command guard and a path jail.
- Verify-on-stop: the agent can't finish while the checks fail.

**Prove.**
- A unit test per tool, error paths first.
- A guard test table with ≥ 15 commands, including evasions (flag order, `;`, subshells).
- One eval row each: bash-only vs +edit, 4 vs 8 tools, truncation size, verify-on-stop on vs off.

**Done when.** Each tool and guard is kept by its score (with a decision record) or removed.

**Checkpoint.** End of Part C: run `swebench-holdout-20` once with the current best and log it.

---

# Part D – Workflow engineering

## M10 – Workflow patterns

**Goal.** Handle long and multi-file tasks better, and stop wasting the big model on easy steps.

**Learn.** prompt chaining, routing, parallelization, orchestrator–workers,
evaluator–optimizer; map-reduce with `Send`; what each pattern costs (time, tokens, one model
server); why extra agents can lower scores; escalation as a designed outcome.

**Read.**
- Anthropic "Building effective agents": workflow patterns
- [Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api): `Send`
- [NLAH ablation](https://arxiv.org/abs/2603.25723)

**Build** (one pattern at a time):
- **Decomposition:** the planner emits subtasks, then implement → check per subtask.
- **Best-of-N:** `Send` fan-out, each attempt isolated, picked by checks. One model server means N× the time.
- **Routing:** easy nodes on `HL_SMALL_MODEL`.
- **Escalation:** after N fails, stop and hand off to a gate with a short failure report.
- **Reviewer:** a fresh-context reviewer. Expect it to sometimes *lower* the score.

**Prove.**
- Fake-runner tests per pattern: fan-out keeps the passing attempt, the router sends easy nodes to the small model, escalation stops after N, decomposition runs every subtask.
- One eval row per pattern, split by the subsets' difficulty strata (`<15 min`, `15 min – 1 h`, `1–4 h`), with time and tokens. Patterns often help one stratum and hurt another.

**Done when.** Each pattern has a kept-or-dropped row.

## M11 – Workflows as plug-ins

**Goal.** A new workflow is assembled from tested blocks, not copy-pasted.

**Learn.** a reusable node library, subgraphs with input/output schemas, a workflow spec
(name, inputs, roles, checks, budgets, model per node), a registry, versioning prompts and
workflows together.

**Read.**
- [Subgraphs](https://docs.langchain.com/oss/python/langgraph/use-subgraphs)
- [Application structure](https://docs.langchain.com/oss/python/langgraph/application-structure)

**Build.**
- `src/harness_lab/library/` (grown out of `core/nodes.py`): context, check, repair-loop, gate and worker subgraphs.
- A registry plus `harness-lab run <workflow>`.
- A **second workflow** made only from library blocks plus new roles in `prompts/agents/`. Pick one that fits a built-in Harbor dataset (`uv run harbor dataset list`), so it can be scored.
- `docs/adding-a-workflow.md`, written by you.

**Prove.**
- Contract tests for every registered workflow: it terminates within its budget, respects the gate, emits a trace, and resumes after a crash.
- Eval rows: bugfix before vs after the refactor (must land within the spread), and the second workflow vs plain Pi on its dataset.

**Done when.** The second workflow landed without changing the first.

---

# Part E – The software factory

## M12 – Generalization and regression gate

**Goal.** Know whether your gains hold on tasks you never tuned on, and stop regressions automatically.

**Learn.** overfitting to a tuning set, contamination (public tasks in the model's training
data), why a newer dataset is a better test, a fast smoke set as a CI check and its
size-vs-time tradeoff.

**Read.**
- [Anthropic – Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- [What does a harness repair?](https://arxiv.org/html/2610.05533)

**Build.**
- Pick a second built-in dataset you never tuned on (e.g. SWE-bench Pro, see `docs/stack.md`), draw a fixed subset with `scripts/make_subsets.py`, and add it to `evals/subsets/`.
- Run Pi and your best workflow on it, and on `swebench-holdout-20`.
- A CI job that runs `tb-sample` and fails if the score drops below the last kept row minus the spread.

**Prove.**
- CI fails on a deliberately injected regression (e.g. `max_tries=0`).
- Eval rows: Pi and the best workflow on the second dataset and the holdout.

**Done when.** You know how much of your gain survives on unseen tasks.

## M13 – Factory operations

**Goal.** Run a real ticket of yours: intake, isolation, review and an audit trail.

**Learn.** a git worktree per ticket, idempotent external side effects (an MR is created
once, even after a resume), audit logs, least-privilege tokens for GitLab / Jira, approval
before anything leaves the machine, queues with one model server, LangGraph Agent Server
concepts (assistants, threads, runs).

**Read.**
- [Application structure](https://docs.langchain.com/oss/python/langgraph/application-structure) and the LangGraph CLI (`langgraph dev`)
- [Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)

**Build.**
- an intake node (GitLab / Jira), a git worktree per ticket, an MR draft as output
- an audit log (every node, input, output, check) and approval before any push
- a network allowlist, cost and time budgets, a queue that respects the model server's concurrency
- serve the registry with `langgraph.json` / `langgraph dev`

**Prove.** Tests with fake GitLab/Jira clients: intake parses a ticket, nothing is pushed
without approval, the MR is created once across a resume, the audit log has every node.

**Done when.** One real ticket goes from intake to MR draft, resumable and auditable.

## M14 – Gardening and self-improvement

**Goal.** Controls rot as models and code change. Remove what stopped helping, and let the
factory propose its own improvements under your control.

**Learn.** ablation studies, harness rot, automated harness search, how self-improvement
loops fool themselves (overfitting the tuning set, gaming the verifier, wins inside the
noise), guards for a system that edits itself.

**Read.**
- [Meta-Harness](https://arxiv.org/html/2603.28052v1)
- [Harnesses that improve themselves](https://arxiv.org/html/2606.09498v1)
- Marmelab 2026: "don't let the harness rot"

**Build.**
1. **Ablation pass:** remove each control in turn, keep only those that matter, expire decision records.
2. **Lessons loop:** a failed tuning-set run → a lesson draft in `prompts/` → your approval → an eval row confirms it.
3. **Improver workflow:** collect traces → diagnose → propose ONE change (a branch) → tuning eval → holdout if better → report → your gate.

| Level | Improver may edit | Risk |
|---|---|---|
| 1 | `prompts/` markdown only | low, start here |
| 2 | config: budgets, tail size, model per node | low |
| 3 | nodes/edges in workflows (tests must pass) | medium |
| 4 | library or harness core | high, later or never |

Guards: one change per proposal. Never touch `evals/`, `tests/` or `src/harness_lab_evals/`.
Holdout only after a tuning win, and a win must exceed the spread. Nothing merges without you.

**Prove.**
- Guard tests: the improver refuses edits outside its level and in `evals/`, `tests/` and `src/harness_lab_evals/`, and makes one change per proposal.
- A dry run where a known-bad proposal is rejected.
- Eval rows for every ablation and proposal, kept or not.

**Done when.** An auto-found change that you approved beats the best on tuning and holdout.
