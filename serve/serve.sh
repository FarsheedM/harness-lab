#!/usr/bin/env bash
# Start a local model server (llama.cpp) for Pi / Harbor / LangGraph.
#
# Usage:  serve/serve.sh main     # Qwen3.8-Flash-Next, port 8080
#         serve/serve.sh small    # Qwen3.8-27B,        port 8081
#
# Install: brew install llama.cpp   (check flags with: llama-server --help)
#
# Cache notes (avoid "hanging" sessions = full prompt re-reads):
#   --jinja + --reasoning-preserve  keep old thinking, so the prompt prefix stays stable
#   -ctxcp                          context checkpoints for Qwen3.8's hybrid layers; raise with -c
#   --parallel 1                    one slot = one conversation keeps its cache
set -euo pipefail

case "${1:-main}" in
  main)
    # TODO: set the GGUF repo:quant you choose for Flash-Next (~70 GB at 4-bit).
    HF="${HL_MAIN_HF:-unsloth/Qwen3.8-Flash-Next-GGUF:UD-Q4_K_XL}"
    ALIAS="${HL_MAIN_MODEL:-qwen3.8-flash-next}"
    PORT=8080
    CTX=131072
    CKPT=16
    ;;
  small)
    HF="${HL_SMALL_HF:-unsloth/Qwen3.8-27B-GGUF:UD-Q4_K_XL}"
    ALIAS="${HL_SMALL_MODEL:-qwen3.8-27b}"
    PORT=8081
    CTX=65536
    CKPT=8
    ;;
  *) echo "usage: $0 main|small" >&2; exit 2 ;;
esac

mkdir -p "$HOME/.llama-logs"

# Bound to 127.0.0.1 only. Docker Desktop / OrbStack reach it via host.docker.internal.
# If containers cannot connect, check your Docker app's host networking before binding wider.
exec llama-server \
  -hf "$HF" \
  --alias "$ALIAS" \
  --host 127.0.0.1 --port "$PORT" \
  -c "$CTX" -ctxcp "$CKPT" \
  -fa on -ctk q8_0 -ctv q8_0 \
  --jinja --reasoning on --reasoning-preserve \
  --parallel 1 \
  --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0 \
  --no-ui \
  2>&1 | tee "$HOME/.llama-logs/${ALIAS}-$(date +%Y%m%d-%H%M%S).log"
