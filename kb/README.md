# Knowledge bases (Phase 6 – only when traces show missing context)

- `code/` – code knowledge: repo map (tree-sitter symbols), later a code graph.
- `docs/` – docs knowledge: local RAG (sqlite-vec or LanceDB + Qwen3-Embedding).

Start with grep + a repo map. Add RAG only if Langfuse traces show the agent
failing because it could not find the right file or rule.
