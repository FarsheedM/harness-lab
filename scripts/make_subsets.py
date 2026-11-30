"""Draw the fixed eval subsets in evals/subsets/ (reproducible, seeded).

  uv run harbor dataset download swe-bench/swe-bench-verified -o /tmp/hl_ds
  uv run harbor dataset download terminal-bench/terminal-bench-2 -o /tmp/hl_ds
  uv run python scripts/make_subsets.py /tmp/hl_ds

Writes only files that don't exist yet: a subset with scores must never change
(make a -v2 file instead). Method in evals/subsets/README.md.
"""

from __future__ import annotations

import random
import sys
import tomllib
from collections import Counter
from pathlib import Path

SEED = 20261130
OUT = Path(__file__).resolve().parents[1] / "evals" / "subsets"

# SWE-bench Verified difficulty labels -> how many per subset (easy, medium, hard).
# >4 hours (3 tasks) is left out: no signal for a local model, only time.
SWE_STRATA = ["<15 min fix", "15 min - 1 hour", "1-4 hours"]
SWE_SUBSETS = {                      # name: (counts per stratum, max tasks per repo)
    "swebench-30.txt": ((12, 15, 3), 8),
    "swebench-holdout-20.txt": ((8, 10, 2), 6),
}
TB_SMOKE = "tb-sample.txt"
TB_SMOKE_SIZE = 10
TB_SKIP_CATEGORIES = {"model-training"}   # slow / GPU-heavy, wrong for a smoke test


def load(ds_dir: Path) -> list[dict]:
    tasks = []
    for t in sorted(ds_dir.iterdir()):
        if (t / "task.toml").exists():
            c = tomllib.loads((t / "task.toml").read_text())
            tasks.append({"name": c["task"]["name"], **c.get("metadata", {})})
    return tasks


def repo(name: str) -> str:
    return name.split("/", 1)[1].split("__", 1)[0]


def draw_swe(tasks: list[dict], rng: random.Random) -> dict[str, list[str]]:
    pool = {s: [t["name"] for t in tasks if t.get("difficulty") == s] for s in SWE_STRATA}
    for names in pool.values():
        rng.shuffle(names)
    taken: set[str] = set()
    out = {}
    for fname, (counts, repo_cap) in SWE_SUBSETS.items():   # tuning first, then holdout
        chosen: list[str] = []
        per_repo: Counter[str] = Counter()
        for stratum, n in zip(SWE_STRATA, counts):
            picked = 0
            for name in pool[stratum]:
                if picked == n:
                    break
                if name in taken or per_repo[repo(name)] >= repo_cap:
                    continue
                chosen.append(name)
                taken.add(name)
                per_repo[repo(name)] += 1
                picked += 1
            if picked < n:
                raise SystemExit(f"{fname}: only {picked}/{n} tasks for '{stratum}'")
        out[fname] = sorted(chosen)
    return out


def draw_tb(tasks: list[dict]) -> list[str]:
    """All easy tasks, then the medium ones with the lowest expert time estimate."""
    ok = [t for t in tasks if t.get("category") not in TB_SKIP_CATEGORIES]
    easy = [t for t in ok if t.get("difficulty") == "easy"]
    medium = sorted((t for t in ok if t.get("difficulty") == "medium"),
                    key=lambda t: (t.get("expert_time_estimate_min") or 1e9, t["name"]))
    return sorted(t["name"] for t in (easy + medium)[:TB_SMOKE_SIZE])


def write(fname: str, names: list[str]) -> None:
    path = OUT / fname
    if path.exists():
        print(f"skip {fname}: exists (never change a scored subset)")
        return
    path.write_text("\n".join(names) + "\n")
    print(f"wrote {fname}: {len(names)} tasks")


def main(root: Path) -> None:
    rng = random.Random(SEED)
    swe = load(root / "swe-bench-verified")
    for fname, names in draw_swe(swe, rng).items():
        write(fname, names)
    write(TB_SMOKE, draw_tb(load(root / "terminal-bench-2")))


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/hl_ds"))
