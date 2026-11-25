---
name: python-bugfix
description: Fix a bug in a Python repository test-first. Use when a task reports wrong behavior in Python code.
---
# Python bug fix, test-first

1. Reproduce: write a small failing test for the reported behavior next to the existing tests.
2. Run it: `python -m pytest -q <test file>` and confirm it fails for the reported reason.
3. Fix the code with the smallest change.
4. Run the new test, then the whole suite: `python -m pytest -q`.
5. Keep the new test. Do not change unrelated tests.
