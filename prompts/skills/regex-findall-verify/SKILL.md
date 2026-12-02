---
name: regex-findall-verify
description: Write and verify a regex that a grader applies with Python re.findall and saves to a file. Use when a task asks for a regex in a file, mentions re.findall or re.MULTILINE, or needs "the last match on a line" or date/IP matching in logs.
---
# Regex for a `re.findall` grader

The grader reads the pattern from a file and compares `re.findall(pattern, text, re.MULTILINE)` to a list of strings. Your own checks must use the exact same call.

## Gotchas

- `findall` returns a **tuple per match when the pattern has 2+ capture groups**. A list of strings then never equals the result. Use `(?:...)` for every group except the one you want returned.
- With exactly **one** capture group, `findall` returns only that group's text. Use this to return the date while a lookahead checks the rest of the line.
- "Only the last match on a line": `^(?=.*IP).*(DATE)`. The greedy `.*` backtracks to the last date. Do not use `.*?`.
- "Not preceded or followed by alphanumerics": `(?<![A-Za-z0-9])` and `(?![A-Za-z0-9])`. Add `.` or `-` to the set only where lookalikes need it (`1.2.3.4.5`, `1134-12-1234`).
- Keep the file to one line without `(?x)`. Whitespace and `#` change meaning in verbose mode.
- Plain alternation beats arithmetic tricks for validation. Days per month:
  `(?:(?:0[13578]|1[02])-(?:0[1-9]|[12]\d|3[01])|(?:0[469]|11)-(?:0[1-9]|[12]\d|30)|02-(?:0[1-9]|[12]\d))`
- Do not narrow a field (for example years 19xx/20xx) unless the task says so.

## Steps

- [ ] 1. Write the simplest pattern that could work to the required file now. A missing file scores 0.
- [ ] 2. Write `cases.json` with the lines from the task text and its lookalikes. Format:
  `[{"text": "line1\nline2", "expect": ["2024-01-02"]}]`
  Include: a multi-date line, a line without an IP, an IP with octet 256, a leading-zero octet, a 5-octet IP, a date glued to letters, an invalid day (`02-30`), and a valid `02-29`.
- [ ] 3. Run `python3 ~/.agents/skills/regex-findall-verify/scripts/check_regex.py <pattern file> cases.json`
- [ ] 4. Fix each reported failure. If you have revised the same pattern three times, rewrite it simpler instead of adding more cases.
- [ ] 5. Finish when the script prints `OK` and the group count is 0 or 1.
