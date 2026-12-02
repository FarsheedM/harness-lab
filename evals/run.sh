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
#   evals/run.sh harness_lab_evals.harbor_agent:LangGraphHarness -d terminal-bench-sample@2.0
#
# For pi this is the same as (values from .env):
#   OPENAI_API_KEY=$LOCAL_KEY uv run harbor run -d terminal-bench-sample@2.0 -a pi \
#     -m openai/$HL_MAIN_MODEL --base-url $HL_BASE_URL \
#     --api-format openai_chat_completions --api-key-name OPENAI_API_KEY
#
# Settings: .env (see .env.example); defaults come from src/harness_lab/config.py.
set -euo pipefail
cd "$(dirname "$0")/.."

[ -f .env ] && set -a && . ./.env && set +a
eval "$(uv run --quiet python -m harness_lab.config)"

AGENT="$1"; shift

# Harbor reads the key from the env var named by --api-key-name.
export OPENAI_API_KEY="$LOCAL_KEY"

MODEL_ARGS=()
if [ "$AGENT" = "pi" ]; then
  # "openai/" = OpenAI-compatible provider; the server speaks chat completions.
  MODEL_ARGS+=(-m "openai/$HL_MAIN_MODEL" --api-format openai_chat_completions)
else
  # Custom agents read the endpoint from harness_lab.config themselves.
  MODEL_ARGS+=(-m "$HL_MAIN_MODEL" --skip-model-parsing-and-provider-mapping)
fi

exec uv run harbor run \
  -a "$AGENT" \
  "${MODEL_ARGS[@]}" \
  --api-key-name OPENAI_API_KEY \
  --base-url "$HL_BASE_URL" \
  --n-concurrent 1 \
  "$@"
