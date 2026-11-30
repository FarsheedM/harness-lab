#!/usr/bin/env bash
# Run a Harbor eval against the remote model server (OpenAI-compatible, in the LAN).
#
# Usage:
#   evals/run.sh <agent> <source> [extra harbor args...]
#
#   <agent>   pi                                           -> baseline (Harbor's built-in Pi)
#             harness_lab_evals.harbor_agent:LangGraphHarness -> your workflow
#   <source>  -d <dataset@version>   or   -p <path/to/tasks>
#
# Examples:
#   evals/run.sh pi -p evals/tasks/
#   evals/run.sh pi -d terminal-bench/terminal-bench-2 $(sed 's/^/-i /' evals/subsets/tb-sample.txt)
#   evals/run.sh pi -d swe-bench/swe-bench-verified $(sed 's/^/-i /' evals/subsets/swebench-30.txt) -k 3
#   evals/run.sh harness_lab_evals.harbor_agent:LangGraphHarness -p evals/tasks/
#
# Settings: .env (see .env.example); defaults come from src/harness_lab/config.py.
set -euo pipefail
cd "$(dirname "$0")/.."

[ -f .env ] && set -a && . ./.env && set +a
eval "$(uv run --quiet python -m harness_lab.config)"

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
