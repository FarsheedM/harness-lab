---
name: service-setup-for-grader
description: Set up a long-running service (sshd, git server, web server) in a sandbox that a grader tests later from the same container. Use when a task says "configure a server", "so that I can git clone/push/curl", or "I'll set up login myself".
---
# Service setup that a grader will test

A grader runs **after you finish**, in the same container, as root, against `localhost`. It cannot use your test keys, and it never sees your shell.

## Gotchas

- The grader logs in **non-interactively with a password** (typically via `expect`). A key-only or root-only setup fails with no hint. "I'll set up login myself" does not mean the grader has credentials.
- So: enable `PasswordAuthentication yes`, create the user named in the task **and** a user `git`, and set both passwords to `password` unless the task names one. Say so in your final answer.
- Services must outlive your shell. Start them with `service ssh start` or `setsid nohup <cmd> >/dev/null 2>&1 &`. Confirm with `ss -ltn` at the very end.
- Git repo: `git init --bare /git/server` (git also resolves `/git/server` to `/git/server.git`). The hook runs as the pushing user, so that user must own the repo and web root. Hook body: `GIT_WORK_TREE=<webroot> git checkout -f`.
- `pkill -f <pattern>` kills your own shell if the pattern appears in your command line. Use `pkill -x <name>` or a pid file.
- `cd` does not persist between tool calls. Use `(cd dir && cmd)`.
- The image may have no `sudo`, no `git`, and a stale apt index. Run `apt-get update` first.

## Steps

- [ ] 1. Install and start the services. Use the reference layout above.
- [ ] 2. Test as the grader would: password login to `localhost`, a fresh clone in a temp dir, commit, push, then `curl`. Use `expect` or `sshpass` with the same URL form the task shows (`git@localhost:/git/server`).
- [ ] 3. Reset the state your test changed. The grader pushes its own first commit, so the repo must have no leftover commits and the web root no leftover files (a stale `hello world v2` fails the content check). Keep the hook, the users, and the running services.
- [ ] 4. Final check: ports listening, hook executable, web root writable by the pushing user, `curl` returns 404 (not a connection error) before any push.
