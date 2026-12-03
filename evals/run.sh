#!/usr/bin/env bash
# Run a Harbor eval on a built-in registry dataset against the remote model server
# (OpenAI-compatible, in the LAN).
#
# Usage:
#   evals/run.sh <agent> -d <dataset@version> [extra harbor args...]
#
#   <agent>   pi                                              -> baseline (Harbor's built-in Pi)
#             harness_lab_evals.harbor_agent:LangGraphHarness -> your workflow
#
# Examples:
#   evals/run.sh pi -d terminal-bench-sample@2.0                     # smoke run
#   evals/run.sh pi -d terminal-bench/terminal-bench-2 $(sed 's/^/-i /' evals/subsets/tb-sample.txt)
#   evals/run.sh pi -d swe-bench/swe-bench-verified $(sed 's/^/-i /' evals/subsets/swebench-30.txt) -k 3
#   evals/run.sh harness_lab_evals.harbor_agent:LangGraphHarness -d terminal-bench-sample@2.0 --ak check_cmd="true"
#   WITH_SKILLS=1 evals/run.sh pi -d terminal-bench/terminal-bench-2 $(sed 's/^/-i /' evals/subsets/tb-sample.txt)
#
# WITH_SKILLS=1 adds prompts/skills/ to the run (default off, for a clean baseline).
# WITH_STEERING=1 appends prompts/steering/*.md to every task instruction (default off).
#
# Settings: .env (see .env.example); defaults come from src/harness_lab/core/config.py.
set -euo pipefail
cd "$(dirname "$0")/.."

[ -f .env ] && set -a && . ./.env && set +a
eval "$(uv run --quiet python -m harness_lab.core.config)"

AGENT="$1"; shift

# Harbor reads the key from the env var named by --api-key-name.
export OPENAI_API_KEY="$LOCAL_KEY"

MODEL_ARGS=()
if [ "$AGENT" = "pi" ]; then
  # Harbor's Pi integration needs the API format for a custom endpoint.
  AGENT_ARGS+=(--ak model_api=openai-completions)
fi

# Skills: off by default, so a baseline run stays a baseline. WITH_SKILLS=1 hands every
# folder in prompts/skills/ to Harbor (--skill); Pi copies them to ~/.agents/skills/.
SKILL_ARGS=()
if [ "${WITH_SKILLS:-0}" = "1" ]; then
  SKILL_ARGS+=(--skill ./prompts/skills)
fi

# Steering: off by default. The Pi agent inside Harbor does not read prompts/steering/, so
# WITH_STEERING=1 appends every prompts/steering/*.md to each task's instruction
# (--extra-instruction-path). It works for any agent, but it lands in the user message,
# not in the system prompt.
STEERING_ARGS=()
if [ "${WITH_STEERING:-0}" = "1" ]; then
  for f in prompts/steering/*.md; do
    STEERING_ARGS+=(--extra-instruction-path "$PWD/$f")
  done
fi

exec uv run harbor run \
  -a "$AGENT" \
  "${MODEL_ARGS[@]}" \
  --api-key-name OPENAI_API_KEY \
  --base-url "$HL_BASE_URL" \
  --n-concurrent 1 \
  --api-format openai_chat_completions \
  "${AGENT_ARGS[@]}" \
  ${SKILL_ARGS[@]+"${SKILL_ARGS[@]}"} \
  ${STEERING_ARGS[@]+"${STEERING_ARGS[@]}"} \
  "$@"
