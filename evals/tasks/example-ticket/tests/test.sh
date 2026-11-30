#!/bin/bash
# Hidden verifier: copied to /tests after the agent finishes. Writes 1 (pass) or 0 (fail).
cd /app
mkdir -p /logs/verifier
if python -m pytest -q /tests/test_hidden.py; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi
