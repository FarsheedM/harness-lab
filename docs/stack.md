# Stack, alternatives and risks

## Approach options

| Option | Idea | Verdict |
|---|---|---|
| **A. Fully local, own harness** (chosen) | LangGraph + Pi + local Qwen + Harbor | Best for learning and control; most work |
| B. A + rare frontier call | Same, but hard planning/review goes to a frontier model after N fails | Best quality per cost; keep switchable by config |
| C. Ready-made factory | Open SWE, OpenHands, Gas Town with a local model | Fast start; tuned for frontier models; read their code for ideas |
| D. Rented GPUs | Bigger open models in the cloud | Better model, no longer local |

## Chosen stack

| Layer | Pick | Alternative | Why |
|---|---|---|---|
| Main model | Qwen3.8-Flash-Next 4-bit (~70 GB) | Qwen3-Coder-Next | strongest that fits 128 GB |
| Small model | Qwen3.8-27B (~17 GB) | Qwen3-Coder-30B-A3B | routing, summaries, easy steps |
| Model server | llama.cpp `llama-server` | LM Studio, MLX | OpenAI API, slots, prompt cache |
| Inner agent | Pi | mini-swe-agent, OpenCode | minimal, extensible, built into Harbor |
| Workflow graph | LangGraph v1 | Microsoft Agent Framework | explicit graphs, checkpoints, `interrupt()` |
| Prompt layer | markdown in `factory/` (steering, agents, skills) | prompts in code | tune prompts without code changes; Pi reads skills/AGENTS.md natively |
| Sandbox | Docker (OrbStack) + git worktrees | Apple `container` | same isolation Harbor uses |
| Evals | Harbor | – | public datasets + own tickets |
| Tracing | Langfuse (self-hosted) | LangSmith | local, per-node traces |
| Code knowledge | repo map (tree-sitter) → code graph | ctags | right files to the agent |
| Docs knowledge | sqlite-vec / LanceDB + Qwen3-Embedding | Chroma | small local RAG |

Memory budget on 128 GB: Flash-Next ~72 GB + 27B ~17 GB + Docker ~12 GB + macOS/cache ~20 GB.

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
and Harbor integrates plain `pi`. Pi "hangs" are mostly server-side cache misses – see Phase 0.

## How the industry does it (references)
- Stripe Minions – blueprints of deterministic + agentic nodes ([part 1](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents))
- LangChain Open SWE – sandbox per task, curated tools, AGENTS.md, middleware ([post](https://www.langchain.com/blog/open-swe-an-open-source-framework-for-internal-coding-agents))
- OpenAI – harness engineering, Symphony ([harness](https://openai.com/index/harness-engineering/), [Symphony](https://openai.com/index/open-source-codex-orchestration-symphony/))
- Curated list of factories: [awesome software factories](https://github.com/pranshuchittora/agent-qa-software-factories-20261031)

## Risks

| Risk | Counter |
|---|---|
| Public benchmarks in Qwen's training data | own tickets (Phase 10), `swebenchpro` |
| Slow local runs → few experiments | small fixed subsets, overnight runs |
| Building infra instead of learning | copy patterns from Open SWE / Stripe |
| RAG too early | only when traces prove missing context |
| Fooling yourself with evals | ≥3 attempts, frozen holdout, oracle check per task |
