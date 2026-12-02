# Course: build a software factory on LangGraph

Learning by doing, driven by evals. LangGraph is the workflow engine. You don't rebuild it,
you learn to use it well. You write the factory code yourself: nodes, workflows, the worker
agent, checks and evals. The starting point is the small bugfix graph already in
`src/harness_lab/`.

At the end you can:
1. Design a factory workflow as a LangGraph graph of code nodes, agent nodes and gates, and
   add a new one in an afternoon.
2. Engineer the harness around a coding agent (tools, context, guards, feedback loops) and
   know which parts earn their place.
3. Run workflows durably: checkpoints, resume, human approval, replay.
4. Prove every change with evals (pass@k, pass^k, time, tokens) and explain failures from traces.

Stack and model setup: `docs/stack.md`. Experiment log: `evals/results.md`.

---

## Eval-driven development (the loop for every module)

```
1. Failure    pick an observed failure (traces, a failed task) or a capability you need
2. Eval       add or choose tasks/checks that expose it; run the current best -> baseline
3. Build      one change (tests first, fake runner, no model needed)
4. Measure    same tasks, same k; compare to the baseline with spread
5. Decide     keep if better by more than the spread, else revert; log the row either way
6. Record     a decision record for every kept control: failure, evidence, expiry
```

It's TDD one level up. Unit tests prove that the code does what you meant. Evals prove that
what you meant actually helps the model.

---

## Principles

| # | Principle | Source |
|---|---|---|
| 1 | **Code owns the flow, agents work inside bounded nodes.** Sequencing, retries and acceptance live in the graph. | [Stripe Minions](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents), [Blueprint First](https://arxiv.org/pdf/2508.02721), [super-simple-software-factory](https://github.com/disler/super-simple-software-factory) |
| 2 | **Guides before, sensors after, few human gates.** | [Thoughtworks](https://www.thoughtworks.com/insights/blog/architecture/engineering-the-harness-a-practical-pattern-for-reliable-coding-agents) |
| 3 | **Scripts over rules.** Prose rules are rarely enforced. Checks are, and their error messages should carry the fix. | [Marmelab 2026](https://marmelab.com/blog/2026/09/24/the-state-of-ai-harness-engineering-2026.html), [OpenAI](https://openai.com/index/harness-engineering/) |
| 4 | **Minimal harness, grown from observed failures.** Every control names its failure and an expiry condition. | Marmelab 2026 |
| 5 | **Few tools, least privilege.** Tool count is a performance setting. | Marmelab 2026, [SWE-agent ACI](https://arxiv.org/abs/2405.15793) |
| 6 | **Small, relevant context.** Progressive disclosure, deterministic retrieval (ripgrep, repo map) before embeddings. | [Harness anatomy study](https://arxiv.org/html/2609.00006) |
| 7 | **Single agent first.** Add agents only for a measured need. Reviewers can lower scores, and long hand-off chains fail. | [NLAH ablation](https://arxiv.org/abs/2603.25723), Marmelab 2026 |
| 8 | **Durable by default.** Persistent checkpointer, resumable runs, idempotent side effects. | [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence) |
| 9 | **Measure honestly.** k ≥ 3, pass@k *and* pass^k, one change at a time, ablate, read transcripts before trusting a score. | [Anthropic evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), [Randomness in agentic evals](https://arxiv.org/html/2602.07150) |
| 10 | **Trace everything.** The trace is the unit of debugging. | Marmelab 2026 |

## Working rules

- Every module from M1 on has the same seven sections, in this order:

  | Section | What it gives you |
  |---|---|
  | **Failure** | the problem this module attacks, ideally one seen in your runs or traces |
  | **Eval first** | the tasks or checks that expose it; run them *before* changing anything (baseline) |
  | **Learn** | the concepts you should be able to explain afterwards |
  | **Read** | 2–4 sources, read before building |
  | **Build** | what to build, as interfaces, never solution code |
  | **Prove** | the tests to write *first* (fake runner / fake model), plus the eval rows that show the effect |
  | **Done when** | the exit check |

  M0 (setup) is the exception: it only has *Goal*, *Do* and *Done when*.
- Graph changes get a fake-runner test (`AGENTS.md`). Prompts and roles stay in `prompts/`.
- Every experiment gets a row in `evals/results.md`, negative results included.
- Kept controls get a decision record: `docs/decisions/NNN-title.md`.

## Overview

| # | Module | You build | Done when | ✓ |
|---|---|---|---|---|
| **A** | **The measuring stick** | | | |
| 0 | Setup | endpoint check, oracle run, Pi smoke test | everything green end to end | |
| 1 | Eval harness | scorer, baseline E000 on built-in subsets | rerun lands within the spread | |
| 2 | Traces and error analysis | per-node tracing, failure taxonomy | ranked top-5 failure list | |
| **B** | **LangGraph and the first workflow** | | | |
| 3 | Own the starting graph | read, test, extend `workflows/bugfix/graph.py` | graph scored next to E000 | |
| 4 | Structured state and outputs | typed state, schema-validated agent output | no unparsed free text between nodes | |
| 5 | Durability and human gates | SQLite checkpointer, resume, approve CLI, replay | `kill -9` mid-run, resume, same result | |
| **C** | **Harness engineering inside the nodes** | | | |
| 6 | Sensors: hard checks | lint/type/test nodes, failure-tail feedback, retry policy | score ↑ vs M3 | |
| 7 | Context engineering | context node, steering, skills, repo map | fewer "wrong file" failures | |
| 8 | Your own worker agent | a ReAct-style LangGraph subgraph with your tools | scored next to Pi as the worker | |
| 9 | Tools and guards | agent-computer-interface experiments, guards, sandbox policy | each tool/guard measured or removed | |
| **D** | **Workflow engineering** | | | |
| 10 | Workflow patterns | decomposition, `Send` fan-out, routing, escalation, reviewer | only measured winners kept | |
| 11 | Workflows as plug-ins | node library, subgraphs, registry, a second workflow | new workflow without touching others | |
| **E** | **The software factory** | | | |
| 12 | Your own tickets | 10–20 real tasks, holdout, CI regression gate | your factory's score on your code is known | |
| 13 | Factory operations | intake, worktrees, MR output, audit, queue, LangGraph server | one real ticket end to end | |
| 14 | Gardening and self-improvement | ablation pass, lessons, improver workflow | an approved auto-found change beats the best | |

Rough time (evenings/weekends): A ≈ 2 weeks, B ≈ 3–4 weeks, C ≈ 5–6 weeks, D ≈ 4 weeks,
then E is continuous.

---

# Part A – The measuring stick

## M0 – Setup

**Goal.** Every moving part works before you measure anything.

**Do.**
1. `cp .env.example .env` and set `HL_LLM_HOST`, `HL_LLM_PORT`, `HL_MAIN_MODEL`, `HL_SMALL_MODEL` and `LOCAL_KEY`.
2. `scripts/check-endpoint.sh`: model ids listed, one chat call, endpoint reachable from Docker.
3. `uv run pytest`: the existing graph and prompt tests.
4. `uv run harbor run -d terminal-bench-sample@2.0 -a oracle` scores 1: the tasks are solvable in your Docker setup.
5. `evals/run.sh pi -d terminal-bench-sample@2.0`: Pi runs end to end against the remote model (the score doesn't matter yet; no infra errors does). The full command and its flags are in the README ("Running evals").

**Done when.** All five are green.

## M1 – Eval harness

**Failure.** Agent runs vary a lot between attempts, so a single run tells you nothing.

**Eval first.** This module *is* the eval.

**Learn.**
- task = instruction + environment + verifier
- the oracle check
- pass@1, pass@k (can it ever?) and pass^k (does it every time?)
- spread, and how many runs you need to detect a change
- a tuning set vs a frozen holdout
- contamination
- outcome vs trajectory grading

**Read.**
- [Harbor docs](https://docs.harborframework.com): tasks, [verifier](https://docs.harborframework.com/tasks/verifier.md), [custom agents](https://docs.harborframework.com/agents/custom-agents.md)
- [Anthropic – Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- [On randomness in agentic evals](https://arxiv.org/html/2602.07150)
- [What does a harness repair?](https://arxiv.org/html/2610.05533)

**Build.** All tasks come from built-in Harbor datasets; no custom tasks until M12.
1. Download one dataset (`uv run harbor dataset download terminal-bench/terminal-bench-2 -o /tmp/hl_ds`) and read two tasks: instruction, environment, verifier and reference solution.
2. `src/harness_lab_evals/score.py`: read Harbor job dirs and print, per task and overall, the mean, pass@k, pass^k, spread, avg time and tokens, plus a ready-to-paste `results.md` row.
3. Fixed subsets are already in `evals/subsets/`: `swebench-30.txt` (tuning), `swebench-holdout-20.txt` (frozen) and `tb-sample.txt` (smoke). Read how they were drawn (`evals/subsets/README.md`), and check the tuning set isn't dominated by one repo.
4. Baseline E000: `tb-sample` with `-k 5`, and `swebench-30` with `-k 3` (commands in the README, "M1 – baseline").

**Prove.**
- Scorer unit tests on hand-made fixtures (all pass, all fail, flaky).
- Row E000, then a rerun of it to measure the spread.

**Done when.** E000 is filled, a rerun lands within the spread, and you know the smallest
improvement that counts.

## M2 – Traces and error analysis

**Failure.** A score says how often runs fail, not why. Without traces you would tune blind
for the rest of the course.

**Eval first.** The failed runs from E000.

**Learn.**
- spans: run → node → agent call / check
- LangGraph callbacks and streaming
- open coding → failure taxonomy
- trajectory checks, which catch runs that passed for the wrong reason

**Read.**
- [Langfuse self-hosting](https://langfuse.com/self-hosting) and its LangGraph integration
- [OTel GenAI semantic conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/)
- [Hamel Husain – Your AI product needs evals](https://hamel.dev/blog/posts/evals/)

**Build.**
- `uv sync --extra tracing` and Langfuse running locally (Docker).
- One trace per graph run with one span per node. Agent nodes record the prompt, the output tail, duration and exit code.
- `src/harness_lab_evals/trajectory.py`: checks over traces or Harbor logs, such as tests run before done, no edits outside the repo, step count and duration.

**Prove.**
- Unit tests for each trajectory check on hand-made logs (one passing, one violating).
- Read 20 failed runs and tag each one (wrong file, wrong plan, broken edit, test misread, loop, timeout, …).
- Show at least one run that passed the verifier but fails a trajectory check.

**Done when.** You have a ranked top-5 failure list with counts. It decides the order of attack in Parts C and D.

---

# Part B – LangGraph and the first workflow

## M3 – Own the starting graph

**Failure.** Code you didn't write is code you can't change safely.

**Eval first.** Run the existing graph on `tb-sample` and `swebench-30`, then compare to E000.

**Learn.** LangGraph's
- `StateGraph`
- state channels and reducers
- nodes as functions that return partial updates
- normal and conditional edges
- super-steps
- `compile()`
- `invoke` / `stream`
- `recursion_limit`
- drawing the graph (`get_graph().draw_mermaid()`)

Also the three node kinds in this repo (agent, code, gate) and the `Runner` seam.

**Read.**
- [LangChain Academy – Intro to LangGraph](https://academy.langchain.com/courses/intro-to-langgraph)
- [Graph API overview](https://docs.langchain.com/oss/python/langgraph/graph-api)
- [Stripe Minions part 1](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents) and [part 2](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents-part-2)

**Build.**
1. Read `workflows/bugfix/` (state + graph), `nodes.py`, `runners.py`, `prompts.py`, `src/harness_lab_evals/harbor_agent.py`, then `prompts/`. Notice the split: the workflow lives in `harness_lab`, and everything that runs it under Harbor lives in `harness_lab_evals`.
2. Add a `stream` mode to the Harbor agent that logs every node update.
3. Draw the graph with `get_graph().draw_mermaid()` and compare it to your own sketch.

**Prove.**
- Tests that pin today's behavior: the prompt for retry 2 contains the failure tail, the cap is respected, and the gate rejects "no".
- Eval rows: `evals/run.sh harness_lab_evals.harbor_agent:LangGraphHarness -d terminal-bench/terminal-bench-2 $(sed 's/^/-i /' evals/subsets/tb-sample.txt) -k 5`, then on `swebench-30` with `-k 3` (`--ak check_cmd="true"` for a pure graph-vs-Pi comparison; Terminal-Bench tasks have no shared test command, so use it there too).

**Done when.** You can draw the graph from memory, explain every edge, and the graph's row
sits next to E000.

## M4 – Structured state and outputs

**Failure.** Free text between nodes breaks silently. A plan the next node can't parse
still "works", but wrong.

**Eval first.** A trajectory check counting runs where the plan was empty, malformed or ignored.

**Learn.**
- typed state (TypedDict / Pydantic)
- reducers for lists and logs
- input/output schemas per graph
- structured output: JSON schema in the prompt, validation in code, one repair retry
- `Command` for update + route

**Read.**
- [Graph API overview](https://docs.langchain.com/oss/python/langgraph/graph-api): state, reducers, `Command`
- [super-simple-software-factory](https://github.com/disler/super-simple-software-factory): typed envelopes between phases

**Build.**
- Planner output as a schema (files, steps, risks), validated in a code node, with one repair attempt and then fail.
- A `history` reducer for node events.
- Pydantic or TypedDict state for `BugfixState`.

**Prove.**
- Fake-runner tests: valid plan, invalid → repaired, invalid twice → fails cleanly.
- An eval row against M3, plus the count from the trajectory check (it should drop to zero).

**Done when.** No node reads unparsed free text from another node, and the score is the same or better.

## M5 – Durability and human gates

**Failure.** Factory runs take long and wait for approvals. A crash or restart must not lose the run or repeat side effects.

**Eval first.** A test that kills a run mid-way and expects resume to finish with no duplicate effects.

**Learn.**
- checkpointers and `thread_id`
- durability modes
- `interrupt()` and `Command(resume=…)`
- state history and time travel (replay or fork from a checkpoint)
- why nodes must be idempotent: a resumed node re-runs from its start
- tasks for side effects

**Read.**
- [Persistence](https://docs.langchain.com/oss/python/langgraph/persistence) and [checkpointers](https://docs.langchain.com/oss/python/langgraph/checkpointers)
- [Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)
- [Inngest – durable execution for agents](https://www.inngest.com/blog/durable-execution-key-to-harnessing-ai-agents)

**Build.**
- `SqliteSaver` for local runs.
- `src/harness_lab/cli.py` (a `[project.scripts]` entry): `harness-lab run bugfix --repo … --ticket …`, `harness-lab approve <thread> yes|no` and `harness-lab history <thread>`.
- Idempotency keys for side-effect nodes (commits, files outside the worktree).
- Replay one failed run from the checkpoint before `implement` with a changed prompt.

**Prove.** Crash in a node, resume, same final state. Gate pause in one process, resume in another.

**Done when.** You can `kill -9` a real run and resume it, and replay a run from any node.

---

# Part C – Harness engineering inside the nodes

Attack these in the order your M2 failure list says, not necessarily in this order.

## M6 – Sensors: hard checks

**Failure.** The model says "done" while tests fail, or fixes one test and breaks another.

**Eval first.** Tasks where the first attempt typically fails a check. Baseline: the M3/M4 graph.

**Learn.**
- deterministic checks as nodes (lint → type → test)
- feeding back only the failure tail
- error messages that say how to fix
- retry caps vs LangGraph `RetryPolicy` (transport errors) vs repair loops (model errors)
- fresh vs continued agent session on retry

**Read.**
- [OpenAI – Harness engineering](https://openai.com/index/harness-engineering/)
- [Marmelab 2026](https://marmelab.com/blog/2026/09/24/the-state-of-ai-harness-engineering-2026.html): "scripts over rules"

**Build** (one change at a time):
1. run the repo's own tests as the check
2. add lint/type checks before tests
3. make the failure-tail length (`LOG_TAIL`) configurable
4. a switch between a fresh and a continued agent session on retry
5. `max_tries` as a run setting

**Prove.**
- Fake-runner tests: a passing check gives an empty log, a failing one gives the tail at the configured length, lint fails before tests run, and the loop stops at `max_tries`.
- One eval row per change: tail short vs long, fresh vs continued, `max_tries` 1 / 3 / 5.

**Done when.** The score is clearly above M3, and each kept check has a decision record.

## M7 – Context engineering

**Failure.** Typically "wrong file" or "ignored the repo's conventions" (check your M2 list).

**Eval first.** Tasks where the ticket doesn't name the file.

**Learn.**
- the four moves: write, select, compress, isolate
- AGENTS.md as a table of contents
- steering vs skills (progressive disclosure)
- a context node: deterministic retrieval (ripgrep, tree-sitter repo map) before RAG
- context rot
- machine-written context files have been measured to hurt

**Read.**
- [Arize – context management in agent harnesses](https://arize.com/blog/context-management-in-agent-harnesses/)
- [Aider repo map](https://aider.chat/docs/repomap.html)
- [Context files study](https://arxiv.org/abs/2602.11988)
- [Claude cookbook – context engineering](https://platform.claude.com/cookbook/tool-use-context-engineering-context-engineering-tools)

**Build** (one change at a time):
1. a shorter `prompts/steering/global.md`
2. a context code node: files named in the ticket, plus ripgrep hits and a repo map, passed into the templates
3. a switch for skills in `prompts/skills/` on vs off
4. RAG over a docs folder (create `kb/` then), only if traces still show "couldn't find it"

**Prove.**
- Fake-runner tests: the context node finds the files the ticket names, its output appears in the planner prompt, and it stays under a size budget.
- One eval row per change, reporting the "wrong file" count from your M2 tags and tokens/task next to the score.

**Done when.** "Wrong file" failures drop clearly at the same or lower tokens/task.

## M8 – Your own worker agent

**Failure.** Pi is a black box inside your nodes. You can't change its loop, its tools or
its context handling, or see why it failed.

**Eval first.** The same subsets with Pi as the worker. That's the bar.

**Learn.**
- the agent loop: model → tool calls → observations → stop
- stop conditions and budgets (steps, tokens, wall time)
- tool errors as observations
- message trimming and summarization for long runs
- the agent as a LangGraph subgraph: a model node, a tool node and a conditional edge
- `create_agent` vs your own subgraph

**Read.**
- [mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent): read the whole loop
- [Anthropic – Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)
- [Harness anatomy study](https://arxiv.org/html/2609.00006): the loop subsystem
- [Subgraphs](https://docs.langchain.com/oss/python/langgraph/use-subgraphs)

**Build.**
- `src/harness_lab/worker/`: a subgraph with its own message state, an OpenAI-compatible chat model on `config.settings`, and one `bash` tool that runs through the `Runner`. It has a step budget and returns a typed result.
- Make the worker a config choice for agent nodes: `pi` or `own`.

**Prove.**
- Tests with a scripted fake model: it stops at the budget, a tool error is fed back, and a malformed tool call is reported to the model.
- Eval rows: the same workflow with `pi` vs `own` as the worker, on `tb-sample` and `swebench-30`.

**Done when.** Your worker is scored next to Pi on `tb-sample` and `swebench-30`, and
you can explain the gap from traces.

## M9 – Tools and guards

**Failure.** Broken edits, loops, dangerous commands, or too many choices for the model.

**Eval first.** The failure tags from M2 that point at tools, plus a guard test table.

**Learn.**
- the agent-computer interface (ACI)
- edit formats
- output truncation and pagination
- tool count as a performance setting
- least privilege per role (planner = read-only)
- pre-tool guards and verify-on-stop
- why "ask" policies decay into rubber-stamping
- sandbox: container, network allowlist (model endpoint only), no secrets in prompts

**Read.**
- [SWE-agent paper](https://arxiv.org/abs/2405.15793)
- [Thoughtworks – engineering the harness](https://www.thoughtworks.com/insights/blog/architecture/engineering-the-harness-a-practical-pattern-for-reliable-coding-agents)
- [Vercel – build an agent harness](https://vercel.com/academy/build-ai-agent-harness)

**Build.**
- Tools for your worker: `read_file(path, offset, limit)`, `search(pattern)`, `edit(path, old, new)` (fails on a missing or non-unique match and says how to fix the call) and `bash`.
- Role tool sets.
- A guard layer before the tool node: a destructive-command guard and a path jail.
- Verify-on-stop: the agent can't finish while the checks fail.

**Prove.**
- A unit test per tool, error paths first.
- A guard test table with ≥ 15 commands, including evasions (flag order, `;`, subshells).
- One eval row each: bash-only vs +edit, 4 vs 8 tools, truncation size, verify-on-stop on vs off.

**Done when.** Each tool and guard has a measured effect and a decision record, or it's gone.

---

# Part D – Workflow engineering

## M10 – Workflow patterns

**Failure.** Long or multi-file tasks fail, or easy steps waste the big model.

**Eval first.** Tag tasks in your set as easy, multi-file and long, and record the current
best per tag. Patterns often help one tag and hurt another.

**Learn.**
- the workflow patterns: prompt chaining, routing, parallelization, orchestrator–workers, evaluator–optimizer
- map-reduce with `Send`, and subgraphs per subtask
- what each pattern costs (time, tokens, one model server)
- why extra agents and hand-offs can lower scores
- escalation as a designed outcome, not a failure

**Read.**
- Anthropic "Building effective agents": workflow patterns
- [Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api): `Send`
- [LangChain – model router in the harness](https://www.langchain.com/blog/how-to-build-a-model-router-in-the-harness)
- [NLAH ablation](https://arxiv.org/abs/2603.25723)

**Build** (one pattern at a time):
- **Decomposition:** the planner emits subtasks (schema), then implement → check per subtask, as a subgraph.
- **Fan-out / fan-in:** best-of-N with `Send`, each attempt in its own worktree or container, picked by checks. One model server means N× the time unless it batches parallel requests.
- **Routing:** easy nodes on `HL_SMALL_MODEL` (candidates in `docs/stack.md`).
- **Escalation:** after N fails, stop and hand off to a gate with a short failure report.
- **Evaluator–optimizer:** a fresh-context reviewer. Expect it to sometimes *lower* the score.

**Prove.**
- Fake-runner tests per pattern: fan-out keeps the attempt that passes checks, the router sends easy nodes to the small model, escalation stops after N, and decomposition runs every subtask.
- One eval row per pattern with per-tag results, time and tokens. Negative results stay in the log.

**Done when.** Each pattern has a kept-or-dropped row, with per-tag results.

## M11 – Workflows as plug-ins

**Failure.** Every new workflow is a copy-paste of the last one, with its own bugs.

**Eval first.**
- The bugfix workflow's current score is the bar. Refactoring it onto the library must land within the spread.
- For the second workflow, pick a built-in Harbor dataset (or a fixed subset of one) that fits it, and score plain Pi on it first. List the registry with `uv run harbor dataset list`.

**Learn.**
- a reusable node library
- subgraphs with input/output schemas as building blocks
- a workflow spec (name, inputs, roles, checks, budgets, model per node)
- a registry
- versioning prompts and workflows together
- config vs code

**Read.**
- [Subgraphs](https://docs.langchain.com/oss/python/langgraph/use-subgraphs): input/output schemas, shared vs private state
- [Application structure](https://docs.langchain.com/oss/python/langgraph/application-structure): graphs registered in `langgraph.json`
- [super-simple-software-factory](https://github.com/disler/super-simple-software-factory): workflows packaged and stamped into repos

**Build.**
- `src/harness_lab/library/` (grown out of `nodes.py`): the context, check, repair-loop, gate and worker subgraphs.
- A registry plus `harness-lab run <workflow>`.
- A **second workflow**, e.g. "add tests for module X" or "dependency upgrade", made only from library blocks plus new roles in `prompts/agents/`.
- `docs/adding-a-workflow.md`, written by you.

**Prove.**
- Contract tests run for every registered workflow: it terminates within its budget, it respects the gate, it emits a trace, and a crash resumes.
- Eval rows: bugfix before vs after the refactor, and the second workflow vs plain Pi.

**Done when.** The second workflow landed without changing the first, and contract tests
run for every registered workflow.

---

# Part E – The software factory

## M12 – Your own tickets

This is the first module with custom Harbor tasks. Until here every eval uses built-in
datasets; create `evals/tasks/` now.

**Failure.** Public benchmarks may be in the model's training data. Your code is the real test.

**Eval first.** Plain Pi on each new ticket is the baseline, and the oracle shows that each task is solvable at all.

**Learn.**
- turning a closed ticket into a task: a pre-fix commit, a hidden test, a reference fix
- leakage (the fix visible in history, or the test in the repo)
- a verifier that rewards the behavior, not the exact patch
- tuning vs holdout on your own code
- a fast smoke set as a CI regression check, and its size-vs-time tradeoff

**Read.**
- [Harbor tasks](https://docs.harborframework.com) and [verifier](https://docs.harborframework.com/tasks/verifier.md)
- [Anthropic – Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents): building tasks from real failures

**Build.**
- 10–20 closed tickets with a clear "done" check, as `evals/tasks/<ticket>/`: a Dockerfile at the pre-fix commit, a hidden test and the reference fix.
- A frozen holdout.
- A small smoke eval in CI that blocks regressions.

**Prove.**
- `-a oracle` scores 1 on every ticket, and a do-nothing run scores 0 (the verifier isn't trivially passable).
- CI fails on a deliberately injected regression.
- Eval rows: Pi and each workflow on your tickets, tuning and holdout separately.

**Done when.** You know each workflow's score on your own code, against the Pi baseline.

## M13 – Factory operations

**Failure.** Real tickets need intake, isolation, review and an audit trail, not a benchmark loop.

**Eval first.** Run the M12 tickets through the full ops path (intake → worktree → MR draft)
instead of Harbor. The score should match the Harbor score within the spread, or the ops
path changed behavior.

**Learn.**
- a git worktree per ticket
- idempotent external side effects (an MR is created once, even after a resume)
- audit logs
- least-privilege tokens for GitLab / Jira
- approval gates before anything leaves the machine
- queues and backpressure with one model server
- LangGraph Agent Server concepts: assistants, threads, runs

**Read.**
- [Application structure](https://docs.langchain.com/oss/python/langgraph/application-structure) and the LangGraph CLI (`langgraph dev`)
- [Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts): approvals through the server API
- [OpenAI – Harness engineering](https://openai.com/index/harness-engineering/): a working copy per task

**Build.**
- an intake node (GitLab / Jira)
- a git worktree or container per ticket
- an MR draft as output
- an audit log (every node, input, output, check)
- approval before any push
- a network allowlist
- cost and time budgets
- a queue that respects the model server's concurrency

Serve the registry with the LangGraph CLI / Agent Server (`langgraph.json`, `langgraph dev`)
so runs, threads and approvals go through one API and Studio.

**Prove.**
- Tests with fake GitLab/Jira clients: intake parses a ticket, nothing is pushed without approval, the MR is created once across a resume, and the audit log has every node.
- An eval row: the M12 tickets through the ops path vs through Harbor.

**Done when.** One real ticket goes from intake to MR draft, resumable and auditable.

## M14 – Gardening and self-improvement

**Failure.** Controls rot: models improve, code changes, and old rules turn into pure cost.

**Eval first.** The current best on tuning and holdout is the bar. Then run an ablation
baseline: the best configuration with each control removed in turn.

**Learn.**
- ablation studies
- expiry conditions and harness rot
- automated harness search
- how self-improvement loops fool themselves: overfitting the tuning set, gaming the verifier, wins inside the noise
- guards for a system that edits itself

**Read.**
- [Meta-Harness](https://arxiv.org/html/2603.28052v1)
- [Harnesses that improve themselves](https://arxiv.org/html/2606.09498v1)
- [What does a harness repair?](https://arxiv.org/html/2610.05533)
- Marmelab 2026: "don't let the harness rot"

**Build.**
1. **Ablation pass:** remove each control in turn and keep only those that matter. Expire decision records.
2. **Lessons loop:** a failed ticket → a lesson draft → your approval → the eval confirms it.
3. **Improver workflow** (a registered workflow): collect → diagnose → propose ONE change (a branch) → tuning eval → holdout if better → report → your gate.

| Level | Improver may edit | Risk |
|---|---|---|
| 1 | `prompts/` markdown only | low, start here |
| 2 | config: budgets, tail size, model per node | low |
| 3 | nodes/edges in workflows (tests must pass) | medium |
| 4 | library or harness core | high, later or never |

Guards: one change per proposal. Never touch `evals/` (tasks, subsets, results), `tests/` or `src/harness_lab_evals/`.
Run the holdout only after a tuning-set win. A win must exceed the spread. Nothing merges
without you.

**Prove.**
- Guard tests for the improver: it refuses edits outside its level, it refuses `evals/`, `tests/` and `src/harness_lab_evals/`, and it makes one change per proposal.
- A dry run where a known-bad proposal is rejected by the guards or the holdout.
- Eval rows for every ablation and every proposal, kept or not.

**Done when.** An auto-found change that you approved beats the best on tuning and holdout.

---

## Rules

1. The checks decide. Never trust the model's "done".
2. Eval first: no change without a baseline row and a measured row.
3. One change per experiment. Compare to the last kept row.
4. k ≥ 3 runs. Report the mean, spread, pass@k and pass^k.
5. Never tune on the holdout.
6. Add a control only after observing its failure. Record why, and when it expires.
7. Few small agent nodes, many code nodes.
8. Every run is isolated, traced and resumable.
9. Code decides what must happen. Markdown in `prompts/` says how the model should work.
