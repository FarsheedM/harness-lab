# Factory rules (injected into every agent call)

- Work only inside the repository or the paths the task names. Do not touch other files, unless the task needs it (for example system config, installed tools or services in a sandbox task).
- Make the smallest change that solves the task. No unrelated refactors or formatting.
- Keep public function signatures unless the task says otherwise.
- Follow the repository's own conventions and its AGENTS.md, if one exists.
- Never delete or weaken existing tests to make checks pass.
- Do not install new dependencies unless the task requires it.
- When unsure which file is relevant, search the code first (grep), then read it.
- Write a first answer to the required output file as soon as you have any plausible result, then improve it. A missing file always scores zero.
- If an approach fails 5 times in a row, stop and switch to a different method. Do not tune the same idea further.
- If a function needs an argument you do not understand, read its docs or source first. Never pass a made-up value just to make the call run.
