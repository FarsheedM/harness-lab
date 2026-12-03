# Stack, alternatives and risks

## Approach options

| Option | Idea | Verdict |
|---|---|---|
| **A. Fully local, own harness** (chosen) | LangGraph + Pi + self-hosted Qwen (LAN endpoint) + Harbor | Best for learning and control; most work |
| B. A + rare frontier call | Same, but hard planning/review goes to a frontier model after N fails | Best quality per cost; keep switchable by config |
| C. Ready-made factory | Open SWE, OpenHands, Gas Town with a local model | Fast start; tuned for frontier models; read their code for ideas |
| D. Rented GPUs | Bigger open models in the cloud | Better model, no longer local |

## Chosen stack

| Layer | Pick | Alternative | Why |
|---|---|---|---|
| Main model | Qwen3.8-Flash-Next (`HL_MAIN_MODEL`) | Qwen3-Coder-Next | strongest available on the model server |
| Small model | open – see below (`HL_SMALL_MODEL`, defaults to main) | – | plan, summaries, easy steps |
| Model server | any OpenAI-compatible endpoint on a separate LAN machine (`HL_LLM_HOST`, `HL_LLM_PORT`) | – | keeps this machine free for Docker + harness; server choice is independent of the harness |
| Worker agent | Pi (reference), plus your own LangGraph worker subgraph (course M8) | mini-swe-agent, OpenCode | Pi is minimal and built into Harbor; your own worker teaches the harness and exposes its loop |
| Workflow engine | LangGraph v1 | Microsoft Agent Framework, Temporal | explicit graphs, checkpoints, `interrupt()`, subgraphs, `Send`; the factory is built on it |
| Prompt layer | markdown in `prompts/` (steering, agents, skills) | prompts in code | tune prompts without code changes; Pi reads skills/AGENTS.md natively |
| Sandbox | Docker (OrbStack) + git worktrees | Apple `container` | same isolation Harbor uses |
| Evals | Harbor | – | built-in registry datasets only (Terminal-Bench, SWE-bench Verified; a second one for generalization in course M12) |
| Tracing | Langfuse (self-hosted) | LangSmith | local, per-node traces |
| Code knowledge | repo map (tree-sitter) → code graph | ctags | right files to the agent |
| Docs knowledge | sqlite-vec / LanceDB + Qwen3-Embedding | Chroma | small local RAG |

Split: the model server only serves models; this machine runs LangGraph, Harbor, Pi and the
Docker task containers. Requirements on the endpoint: OpenAI chat completions with tool
calling, reachable from inside Docker containers.

## Small model candidates (undecided)

Pi nodes need a model that can drive a full tool loop. Tests of the Nemotron family found a
capability floor: ~12B could not run the loop at all, 30B-A3B worked for narrow jobs
([Tessl](https://tessl.io/blog/how-small-can-an-agent-model-get-the-nemotron-floor)).
Pick by an A/B in course M10 (routing), not by vendor numbers (harnesses differ).

| Candidate | For | Note |
|---|---|---|
| Nemotron 3.5 Lightning 30B-A3B | fast execution steps, reviewer from another family | weaker coder than Qwen3.6-35B-A3B in NVIDIA's own harness; OpenMDW-1.1 license ([NVIDIA](https://developer.nvidia.com/blog/nvidia-nemotron-3-5-lightning-delivers-fast-accurate-specialized-task-execution-for-long-running-agents/), [comparison](https://www.how2shout.com/tools/best-local-coding-model.html)) |
| Qwen3.6-35B-A3B | small Pi agent nodes | stronger coder, Apache 2.0, same family as main |
| Qwen3.8-27B | small Pi agent nodes | strongest coder of the three; dense, slower, reasoning-heavy |
| Nemotron 3 Nano 4B / 3.5 Bolt E4B | direct API calls only (routing, failure tagging) | below the floor for Pi tool loops |

The model server must have memory for the main and the small model at the same time.

## Graph framework alternatives

| Framework | Good at | For this project |
|---|---|---|
| LangGraph v1 | explicit graphs, checkpoints, gates | chosen |
| Microsoft Agent Framework | graph workflows, checkpoints, HITL | solid second; Azure/.NET leaning |
| Pydantic AI (pydantic-graph) | type-safe Python | weaker gates/resume |
| Google ADK | sequential/parallel/loop agents | less graph control |
| Temporal | crash-proof long runs | add later if runs must survive days |
| Archon | YAML DAG workflows, worktrees | less to build, less to learn |

## Why not oh-my-pi
Fork of Pi with more features, but its own cache/hang bug reports
([#3033](https://github.com/can1357/oh-my-pi/issues/3033), [#12319](https://github.com/can1357/oh-my-pi/issues/12319)),
and Harbor integrates plain `pi`.

## How the industry does it (references)
- Stripe Minions – blueprints of deterministic + agentic nodes ([part 1](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents))
- LangChain Open SWE – sandbox per task, curated tools, AGENTS.md, middleware ([post](https://www.langchain.com/blog/open-swe-an-open-source-framework-for-internal-coding-agents))
- OpenAI – harness engineering, Symphony ([harness](https://openai.com/index/harness-engineering/), [Symphony](https://openai.com/index/open-source-codex-orchestration-symphony/))
- Curated list of factories: [awesome software factories](https://github.com/pranshuchittora/agent-qa-software-factories-20261031)

## Risks

| Risk | Counter |
|---|---|
| Public benchmarks in Qwen's training data | frozen holdout, a newer built-in dataset such as `swebenchpro` (course M12) |
| Slow local runs → few experiments | small fixed subsets, overnight runs |
| Model server down / unreachable mid-run | `scripts/check-endpoint.sh` before every eval; failed runs from it are infra errors, not scores |
| Open LLM endpoint in the LAN | API key on the server (`LOCAL_KEY`) or firewall it to this machine |
| Network-limited task sandboxes block the model | containers must still reach `HL_LLM_HOST:HL_LLM_PORT` (allowlist it) |
| Building infra instead of learning | copy patterns from Open SWE / Stripe |
| RAG too early | only when traces prove missing context |
| Fooling yourself with evals | ≥3 attempts, frozen holdout, oracle check per task |