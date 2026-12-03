#!/usr/bin/env bash
# Check the remote model server (OpenAI-compatible, on another machine in the LAN).
# The model is NOT served from this machine; this only verifies it is reachable.
#
# Usage:  scripts/check-endpoint.sh            # from this host, plus from inside Docker
#         scripts/check-endpoint.sh --no-docker
#
# Checks:
#   1. GET  <base url>/models lists HL_MAIN_MODEL and HL_SMALL_MODEL
#   2. one tiny chat completion on the main model
#   3. the same /models call from inside a container (what Pi in Harbor sees)
set -euo pipefail
cd "$(dirname "$0")/.."

[ -f .env ] && set -a && . ./.env && set +a
# Defaults come from src/harness_lab/core/config.py (single source).
eval "$(uv run --quiet python -m harness_lab.core.config)"
BASE="$HL_BASE_URL"
KEY="$LOCAL_KEY"

echo "endpoint: $BASE"

models="$(curl -fsS --max-time 10 -H "Authorization: Bearer $KEY" "$BASE/models")" \
  || { echo "FAIL: $BASE/models not reachable from this host" >&2; exit 1; }
for m in $(printf '%s\n%s\n' "$HL_MAIN_MODEL" "$HL_SMALL_MODEL" | sort -u); do
  if printf '%s' "$models" | grep -q "\"$m\""; then
    echo "ok: model '$m' is listed"
  else
    echo "FAIL: model '$m' not in $BASE/models:" >&2
    printf '%s\n' "$models" >&2
    exit 1
  fi
done

body=$(printf '{"model":"%s","messages":[{"role":"user","content":"Reply with OK."}],"max_tokens":512}' "$HL_MAIN_MODEL")
start=$(date +%s)
curl -fsS --max-time 300 -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
  -d "$body" "$BASE/chat/completions" >/dev/null \
  || { echo "FAIL: chat completion on '$HL_MAIN_MODEL'" >&2; exit 1; }
echo "ok: chat completion on '$HL_MAIN_MODEL' ($(( $(date +%s) - start ))s)"

if [ "${1:-}" != "--no-docker" ]; then
  docker info >/dev/null 2>&1 \
    || { echo "FAIL: Docker/Podman daemon not reachable (try: podman machine start)" >&2; exit 1; }

  # The Podman machine defaults to gVisor (runsc), which rejects SELinux labels
  # ("SELinux is not supported: ... OCI runtime error"). Disable labels per container
  # instead of changing the machine's runtime config.
  rc=0
  docker run --rm --security-opt label=disable curlimages/curl:8.17.0 -fsS --max-time 10 \
    -H "Authorization: Bearer $KEY" "$BASE/models" >/dev/null || rc=$?
  case $rc in
    0) echo "ok: reachable from inside Docker" ;;
    125|126|127)
      echo "FAIL: container did not start (docker exit $rc); see the runtime error above" >&2
      exit 1 ;;
    *)
      echo "FAIL: $BASE not reachable from inside Docker (curl exit $rc)." >&2
      echo "      If 'podman machine ssh curl $BASE/models' also fails, allow Local Network" >&2
      echo "      access for podman/gvproxy/vfkit in macOS Privacy & Security, then restart the machine." >&2
      exit 1 ;;
  esac
fi
