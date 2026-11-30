"""harness-lab evals: measures the factory, is never imported by it.

Dependency direction is one way: harness_lab_evals -> harness_lab.
Holds the Harbor integration (agent + container runner) and, later, the scorer and
trajectory checks. Eval data (tasks, subsets, results) lives in evals/ at the repo root.
"""
