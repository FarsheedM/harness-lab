"""Loads the markdown layer of the harness from prompts/.

  prompts/steering/*.md      -> rules prepended to every agent prompt
  prompts/agents/<name>.md   -> frontmatter (name, description, model) + prompt template
  prompts/skills/<name>/     -> Pi skills (the eval harness copies them into the container)
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import yaml

PROMPTS_DIR = Path(os.environ.get("HL_PROMPTS_DIR",
                                  Path(__file__).resolve().parents[2] / "prompts"))


@dataclass(frozen=True)
class AgentSpec:
    name: str
    description: str
    model: str       # "main" | "small" -> resolved in nodes.agent_node
    template: str


@cache
def load_agent(name: str, prompts_dir: Path = PROMPTS_DIR) -> AgentSpec:
    text = (prompts_dir / "agents" / f"{name}.md").read_text()
    meta, body = _split_frontmatter(text)
    return AgentSpec(
        name=meta.get("name", name),
        description=meta.get("description", ""),
        model=meta.get("model", "main"),
        template=body.strip() + "\n",
    )


@cache
def load_steering(prompts_dir: Path = PROMPTS_DIR) -> str:
    files = sorted((prompts_dir / "steering").glob("*.md"))
    return "\n\n".join(f.read_text().strip() for f in files)


def skills_dir(prompts_dir: Path = PROMPTS_DIR) -> Path:
    return prompts_dir / "skills"


def render(spec: AgentSpec, state: dict, prompts_dir: Path = PROMPTS_DIR) -> str:
    """Steering rules + the agent's template filled from the state."""
    body = spec.template.format_map(_Default(state))
    steering = load_steering(prompts_dir)
    return f"{steering}\n\n---\n\n{body}" if steering else body


def _split_frontmatter(text: str) -> tuple[dict, str]:
    if text.startswith("---"):
        _, fm, body = text.split("---", 2)
        return yaml.safe_load(fm) or {}, body
    return {}, text


class _Default(dict):
    """format_map helper: missing state keys become empty strings."""

    def __missing__(self, key):
        return ""
