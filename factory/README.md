# factory/ – the markdown layer of the harness

Code (`src/harness_lab/`) decides **what must happen**: order, loops, checks, gates.
These files decide **how the model should work**. Edit them to run prompt experiments
without touching code – one change per experiment, logged in `evals/results.md`.

| Path | Type | Loaded |
|---|---|---|
| `steering/*.md` | factory-wide rules | prepended to every agent call |
| `agents/<name>.md` | one role: frontmatter (`name`, `description`, `model: main\|small`) + prompt template with `{state_keys}` | when a graph node uses that agent |
| `skills/<name>/SKILL.md` | task recipes (Pi skill format) | copied to `~/.agents/skills` in the container; Pi picks them when relevant |

Notes
- The target repo's own `AGENTS.md` is read by Pi natively (it runs in the repo dir).
- `/Users/farsheed/proj/harness-lab/AGENTS.md` is different: rules for developing harness-lab itself.
- Template placeholders that are missing in the state become empty strings.
