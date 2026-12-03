"""The markdown layer: agent files, steering, rendering."""

from harness_lab.core.prompts import load_agent, load_steering, render, skills_dir


def test_agent_files_load():
    for name in ("planner", "implementer"):
        spec = load_agent(name)
        assert spec.name == name
        assert spec.model in ("main", "small")
        assert "{task}" in spec.template


def test_render_has_steering_and_state():
    prompt = render(load_agent("implementer"), {"task": "fix qty", "plan": "1. step"})
    assert load_steering().splitlines()[0] in prompt      # rules come first
    assert "fix qty" in prompt and "1. step" in prompt
    assert "{check_log}" not in prompt                     # missing key -> empty


def test_skills_have_frontmatter():
    for skill in skills_dir().glob("*/SKILL.md"):
        text = skill.read_text()
        assert text.startswith("---") and "description:" in text
