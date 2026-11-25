# Phases – the learning and build path

Goal: an enterprise-grade local software factory (reliable, measurable, isolated, traceable)
that needs no frontier model for most tickets. You get there by **harness engineering**
(making a weaker model's mistakes cheap, caught early and retried) and **graph engineering**
(workflows with agent, code and gate nodes), measured with **Harbor**.

The loop for every phase:

```
learn (read) → build (one change) → measure (Harbor, -k 3) → keep only if the score goes up
```

Log every run in `evals/results.md`. Stack choices and alternatives: `docs/stack.md`.

## Overview

| # | Phase | Build | Learn | Done when | ✓ |
|---|---|---|---|---|---|
| 0 | Model serving | `serve/serve.sh main`, Pi chats with it | quants, context, KV cache | warm turns reuse the cache | |
| 1 | Baseline | `evals/run.sh pi` on TB sample + `swebench-30`, `-k 3` | evals, variance, pass@k | E000 row filled | |
| 2 | Agent loop | run + read mini-swe-agent | what a harness is | you can explain every line | |
| 3 | First graph | `graphs/bugfix.py` via `LangGraphHarness` | state, nodes, edges, checkpoints | ≥ baseline | |
| 4 | Hard checks | lint/type/test nodes, retry with error, fresh context | feedback loops | score ↑ vs 3 | |
| 5 | Tracing | Langfuse, tag failures | error analysis | top-5 failure list | |
| 6 | Context + KB | steering, skills, repo map; RAG only if traces demand it | context engineering | fewer "wrong file" fails | |
| 7 | Small steps | planner → one-file subtasks | decomposition | fewer long-task fails | |
| 8 | Best-of-N + checker | 3 tries in parallel, pick by tests; reviewer node | sampling, verifier vs generator | score ↑, cost known | |
| 9 | Router + escalation | 27B for easy nodes; stop/ask after N fails | cost/speed tradeoffs | same score, faster | |
| 10 | Own tickets | 10–20 real tickets as `tasks/` | real-world validity | score on your code known | |
| 11 | Factory ops | intake (Jira/GitLab), gates, audit log, MR output | ops, security | one real ticket end-to-end | |
| 12 | Self-improvement | improver agent: failures → one proposal → Harbor → your approval | automated harness search | an approved, auto-found change beats the best | |

Rough time (evenings/weekends): phases 0–3 ≈ 3–4 weeks, 4–9 ≈ 2–3 months, then continuous tuning.
Phase 12 starts only after phase 9 (needs a stable baseline, tracing and a frozen holdout).

---

## Phase 0 – Model serving

**Goal:** both models served locally, OpenAI-compatible, with a stable prompt cache.

**Read**
- [llama.cpp server README](https://github.com/ggml-org/llama.cpp/tree/master/tools/server) – flags, slots, caching
- [Humble Pi (Qwen3.8 27B) gist](https://gist.github.com/joematthews/69e60b357470487618a0b14b0aabecb8) – working Pi + llama.cpp + Qwen3.8 flags
- [Pi system prompt and KV cache](https://skjoldrun.github.io/docs/other/pi-agent-system-prompt-kv-cache.html) – why sessions "hang" (full prompt re-reads)

**Do**
1. `brew install llama.cpp`, check flags with `llama-server --help`.
2. Set the GGUF repo in `serve/serve.sh`, run `serve/serve.sh main`.
3. `curl -s http://127.0.0.1:8080/v1/models`.
4. Install Pi on the host, point it at the server, chat 5 turns.
5. In the server log, warm turns should only process the new tokens.

**Measure:** tokens/s for prompt and generation; RAM use. Write them in `evals/results.md` notes.

**Done when:** turn 2+ is fast (cache reused) and memory leaves ≥20 GB free.

---

## Phase 1 – Baseline

**Goal:** a trustworthy number for "plain Pi + local Qwen" that every later change is compared to.

**Read**
- [Harbor docs](https://docs.harborframework.com) – tasks, agents, jobs
- [Harbor: local models / auth resolution](https://docs.harborframework.com/agents/agent-auth-resolution.md) – `--base-url`, `--skip-model-parsing-and-provider-mapping`
- [Harbor verifier](https://docs.harborframework.com/tasks/verifier.md) – how rewards are written
- [What does a harness repair?](https://arxiv.org/html/2610.05533) – how to not fool yourself with evals

**Do**
1. Start Docker (Docker Desktop or OrbStack); give it 8–16 GB.
2. `uv run harbor run -p tasks/example-ticket -a oracle` → must score 1.
3. `evals/run.sh pi -d terminal-bench-sample@2.0` (smoke test).
4. Pick fixed subsets: `evals/subsets/swebench-30.txt` (tuning) and `swebench-holdout-20.txt` (frozen).
5. `evals/run.sh pi -d swebench-verified@1.0 $(sed 's/^/-i /' evals/subsets/swebench-30.txt) -k 3`
6. Browse with `uv run harbor view jobs -p 8090`.

**Measure:** mean reward, spread across the 3 attempts, avg time per task.

**Done when:** row E000 is filled and a rerun lands within the spread.

---

## Phase 2 – Agent loop basics

**Goal:** understand what a harness is by reading the smallest one that works.

**Read**
- [mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent) – ~100-line agent, bash only
- [Anthropic – Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) – workflows vs agents, core patterns

**Do**
1. Read mini-swe-agent's main loop end to end.
2. Run it in Harbor on the same subset: `evals/run.sh mini-swe-agent ...` (check the agent's kwargs with `uv run harbor agent --help`).
3. Write down 3 differences vs Pi that could explain score differences.

**Done when:** you can explain each line of the loop and compare its score to E000.

---

## Phase 3 – First graph

**Goal:** the same task run as an explicit LangGraph workflow, at least as good as the baseline.

**Read**
- [LangChain Academy – Intro to LangGraph](https://academy.langchain.com/courses/intro-to-langgraph) – free course
- [LangGraph docs](https://docs.langchain.com/oss/python/langgraph/overview) – state, nodes, edges, persistence, interrupts
- [Harbor custom agents](https://docs.harborframework.com/agents/custom-agents.md)

**Do**
1. Read the code layer: `src/harness_lab/graphs/bugfix.py`, `nodes.py`, `runners.py`, `prompts.py`, `harbor_agent.py`.
2. Read the markdown layer: `factory/README.md`, then `factory/agents/*.md` and `factory/steering/global.md`.
3. `uv run pytest` – understand each test.
4. `evals/run.sh harness_lab.harbor_agent:LangGraphHarness -p tasks/`
5. Then on `swebench-30` with `-k 3`. SWE-bench needs a per-task `check_cmd`; start with `--ak check_cmd="true"` (no own checks) to get a pure graph-vs-Pi comparison.

**Done when:** score ≥ E000.

---

## Phase 4 – Hard checks

**Goal:** the checks decide, not the model.

**Read**
- [OpenAI – Harness engineering](https://openai.com/index/harness-engineering/) – checks and repo as source of truth
- [Stripe Minions part 1](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents) and [part 2](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents-part-2) – blueprints: deterministic + agentic nodes

**Do (one experiment each)**
1. Run the repo's existing tests as the check node.
2. Add lint/type check nodes before tests.
3. Feed only the failure tail back (`{check_log}` in `factory/agents/implementer.md`, size = `LOG_TAIL` in `nodes.py`); try shorter vs longer tails.
4. Fresh context per retry (new Pi session) vs continued session.
5. Tune `max_tries` (1, 3, 5).

**Done when:** score clearly above Phase 3.

---

## Phase 5 – Tracing and error analysis

**Goal:** know *why* runs fail, not just how often.

**Read**
- [Langfuse self-hosting](https://langfuse.com/self-hosting)
- [Harbor `analyze`](https://docs.harborframework.com) – `uv run harbor analyze --help`

**Do**
1. `uv sync --extra tracing`, run Langfuse locally (Docker).
2. Send one trace per graph run, one span per node.
3. Read 20 failed runs. Tag each: wrong file, wrong plan, broken edit, test misread, timeout, loop.

**Done when:** you have a ranked top-5 failure list. It decides what phases 6–9 attack first.

---

## Phase 6 – Context and knowledge bases

**Goal:** the agent gets the right files and rules, and nothing else.

**Read**
- [Open SWE](https://www.langchain.com/blog/open-swe-an-open-source-framework-for-internal-coding-agents) – AGENTS.md + task context at start
- [Aider repo map](https://aider.chat/docs/repomap.html) – tree-sitter symbol map
- [sqlite-vec](https://github.com/asg017/sqlite-vec) and [Qwen3-Embedding](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) – local RAG, only if needed

**Do (in this order, measure each)**
1. Tune `factory/steering/global.md` (factory rules in every prompt); check that Pi reads the target repo's own `AGENTS.md`.
2. A context node: repo map + files named in the ticket, passed into the agent templates.
3. Skills in `factory/skills/` (e.g. `python-bugfix`): measure with vs without.
4. Only if traces still show "couldn't find it": RAG over docs in `kb/docs/`.

**Done when:** "wrong file" failures drop clearly.

---

## Phase 7 – Small steps

**Goal:** each agent call does one small, checkable thing.

**Do**
1. Planner outputs a JSON list of subtasks (one file or function each).
2. Loop node runs implement → check per subtask.
3. Compare against single-shot implement.

**Done when:** long/multi-file tasks fail less.

---

## Phase 8 – Best-of-N and a separate checker

**Goal:** use cheap local compute to buy quality.

**Read**
- [Meta-Harness](https://arxiv.org/html/2603.28052v1) – automated harness search
- [Harnesses that improve themselves](https://arxiv.org/html/2606.09498v1)

**Do**
1. N=3 implement attempts in separate worktrees/containers; keep the one that passes checks.
2. Reviewer node: fresh context, compares diff to the ticket, can send back once.
3. Measure score and time; N costs N× time on one machine.

**Done when:** score ↑ and the time cost is known.

---

## Phase 9 – Router and escalation

**Goal:** same quality, faster; know when to stop.

**Read**
- [LangChain – model router in the harness](https://www.langchain.com/blog/how-to-build-a-model-router-in-the-harness)

**Do**
1. Run plan/summary nodes on the 27B (`serve/serve.sh small`), implement on Flash-Next.
2. After N failed loops: stop and hand off to you (gate), with a short failure report.
3. Optional (option B in `docs/stack.md`): one frontier call for planning only.

**Done when:** same score, lower time per task.

---

## Phase 10 – Your own tickets

**Goal:** prove it on your code, not only on public benchmarks (Qwen may have seen them).

**Do**
1. Pick 10–20 closed tickets that have a test or clear "done" check.
2. One `tasks/<ticket>/` each: Dockerfile at the pre-fix commit, hidden test, reference fix.
3. `-a oracle` must score 1 on each.
4. Run baseline (Pi) and your best graph on them.

**Done when:** you know your factory's score on your own code.

---

## Phase 11 – Factory operations

**Goal:** from ticket to merge request without you in the middle, but with you at the gate.

**Do**
1. Intake node: read the ticket (Jira/GitLab) into state.
2. Run in a git worktree per ticket (`LocalRunner`), persistent checkpoints (`SqliteSaver`).
3. Gate node with real `interrupt()`; resume from CLI or a small UI.
4. Output: branch + MR draft. Audit log: every node, input, output, check result.
5. Security: no secrets in prompts, network-limited sandboxes, human approval before any push.

**Done when:** one real ticket goes end to end.

---

## Phase 12 – Self-improvement (with your approval)

**Goal:** automate the outer loop. The harness proposes its own improvements; you stay the gate.

**Read**
- [Meta-Harness](https://arxiv.org/html/2603.28052v1) – automated harness search
- [Harnesses that improve themselves](https://arxiv.org/html/2606.09498v1)
- [What does a harness repair?](https://arxiv.org/html/2610.05533) – how such loops fool themselves

**The loop**

```
1. Collect   failed runs from Harbor + Langfuse traces
2. Diagnose  improver agent reads failures → names the top failure type
3. Propose   ONE small change, as a git branch
4. Test      Harbor on the tuning set (-k 3) vs the current best
5. Guard     if better: run the frozen holdout once
6. Report    diff + scores + failure examples → you
7. Gate      approve → merge, new best  |  reject → reason saved, not proposed again
```

**What the improver may change (open up step by step)**

| Level | May edit | Risk |
|---|---|---|
| 1 | `factory/steering`, `factory/agents`, `factory/skills` (markdown only) | low – start here |
| 2 | config: `max_tries`, `LOG_TAIL`, model per node | low |
| 3 | new nodes/edges in `src/harness_lab/graphs/` (tests must pass) | medium |
| 4 | harness core code | high – later or never |

**Guards**
1. One change per proposal.
2. Never touches `evals/`, `tasks/`, `tests/` or the holdout list (no gaming its own score).
3. Holdout runs only on candidates that already won on the tuning set.
4. A proposal must beat the current best by more than the spread, not by luck.
5. Nothing merges without your approval.

**Lighter learning (can start earlier, still measured)**

| Kind | Flow |
|---|---|
| Lessons | after a failed ticket, draft a lesson → you approve → `factory/steering/lessons.md` → Harbor confirms it helps |
| Skills | a repeating pattern → draft `factory/skills/<name>/SKILL.md` → you approve → Harbor check |

**Do**
1. `factory/agents/improver.md`: reads failure summaries, outputs one proposal (diff + reason + expected effect).
2. `graphs/improve.py`: collect → diagnose → propose → test → guard → report → gate (`interrupt()`).
3. Proposal store: `evals/proposals/<id>/` with diff, scores, decision and your reason.
4. Run it overnight on level 1 only; review proposals in the morning.

**Done when:** an auto-found, approved change beats the current best on tuning and holdout.

---

## Rules
1. The checks decide. Never trust the model's "done".
2. One change per experiment; compare to the previous kept row.
3. ≥3 attempts per task; report mean and spread.
4. Never tune on `swebench-holdout-20.txt`.
5. Few, small agent nodes; many code nodes.
6. Every run isolated (container/worktree), traced, replayable.
7. Code decides what must happen; markdown in `factory/` says how the model should work.
   A prompt experiment = an edit in `factory/` only, logged like any other experiment.
