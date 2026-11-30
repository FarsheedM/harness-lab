# Fixed task subsets

One full Harbor task name per line (`org/task`), used as `$(sed 's/^/-i /' <file>)`.
Never change a subset once it has scores; make a new file instead (e.g. `swebench-30-v2.txt`).

| File | Dataset | Use |
|---|---|---|
| `swebench-30.txt` | `-d swe-bench/swe-bench-verified` | tuning set: look at failures, tune on it |
| `swebench-holdout-20.txt` | `-d swe-bench/swe-bench-verified` | frozen test set: only run, never tune on it |
| `tb-sample.txt` | `-d terminal-bench/terminal-bench-2` | smoke test |

## How they were drawn

`scripts/make_subsets.py`, seed `20261130`, from the datasets' `task.toml` metadata:

- **SWE-bench Verified** (500 tasks), stratified by its difficulty label, with `>4 hours`
  (3 tasks) excluded. The two sets don't overlap. Each has a per-repo cap, so django
  (46% of the dataset) doesn't dominate.

  | Set | `<15 min` | `15 min – 1 h` | `1–4 h` | Max per repo |
  |---|---|---|---|---|
  | tuning 30 | 12 | 15 | 3 | 8 |
  | holdout 20 | 8 | 10 | 2 | 6 |

- **Terminal-Bench 2** (89 tasks): all `easy` tasks plus the `medium` tasks with the lowest
  expert time estimate, skipping `model-training` (10 total).

Report scores per difficulty stratum too. A change that only helps the easy third is a
different finding than one that helps across the board.
