#!/usr/bin/env bash
# Run a Harbor eval against the local model.
#
# Usage:
#   evals/run.sh <agent> <source> [extra harbor args...]
#
#   <agent>   pi                                    -> baseline (Harbor's built-in Pi)
#             harness_lab.harbor_agent:LangGraphHarness -> your graph harness
#   <source>  -d <dataset@version>   or   -p <path/to/tasks>
#
# Examples:
#   evals/run.sh pi -d terminal-bench-sample@2.0
#   evals/run.sh pi -d swebench-verified@1.0 $(sed 's/^/-i /' evals/subsets/swebench-30.txt) -k 3
#   evals/run.sh harness_lab.harbor_agent:LangGraphHarness -p tasks/
set -euo pipefail
cd "$(dirname "$0")/.."

[ -f .env ] && set -a && . ./.env && set +a
: "${HL_BASE_URL:?set HL_BASE_URL (see .env.example)}"
: "${HL_MAIN_MODEL:?set HL_MAIN_MODEL}"

AGENT="$1"; shift

AGENT_ARGS=()
if [ "$AGENT" = "pi" ]; then
  # Harbor's Pi integration needs the API format for a custom endpoint.
  AGENT_ARGS+=(--ak model_api=openai-completions)
fi

exec uv run harbor run \
  -a "$AGENT" \
  -m "$HL_MAIN_MODEL" \
  --skip-model-parsing-and-provider-mapping \
  --api-key-name LOCAL_KEY \
  --base-url "$HL_BASE_URL" \
  --n-concurrent 1 \
  "${AGENT_ARGS[@]}" \
  "$@"
