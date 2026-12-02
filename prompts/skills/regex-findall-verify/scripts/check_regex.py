#!/usr/bin/env python3
"""Check a regex file the way a re.findall grader would.

Usage: check_regex.py PATTERN_FILE CASES_JSON
CASES_JSON: [{"text": "...", "expect": ["match1", ...]}, ...]
Exit 0 if all cases pass and the pattern has at most 1 capture group.
"""
import json
import re
import sys


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    with open(sys.argv[1]) as f:
        pattern = f.read().strip()
    with open(sys.argv[2]) as f:
        cases = json.load(f)
    try:
        rx = re.compile(pattern, re.MULTILINE)
    except re.error as e:
        print(f"INVALID REGEX: {e}")
        return 1
    bad = 0
    print(f"groups: {rx.groups}")
    if rx.groups > 1:
        print("FAIL: more than 1 capture group; findall returns tuples. Use (?:...).")
        bad += 1
    for i, c in enumerate(cases):
        got = re.findall(pattern, c["text"], re.MULTILINE)
        if got != c["expect"]:
            bad += 1
            print(f"FAIL case {i}: expected {c['expect']!r}, got {got!r}\n  text: {c['text']!r}")
    print("OK" if not bad else f"{bad} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
