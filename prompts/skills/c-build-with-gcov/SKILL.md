---
name: c-build-with-gcov
description: Build a C project from source with gcov coverage instrumentation (--coverage, ./configure --gcov) and put the binary on PATH. Use when a task says "compile X in /app/X with gcov", "with coverage instrumentation", or checks for .gcda files.
---
# C build with gcov that a grader will check

A grader runs **after you finish**. It runs the installed binary, then looks for `.gcda` files under the folder named in the task (for example `/app/sqlite`). Zero files found means failure, even if the build and the binary work.

## Why builds go wrong

The compiler bakes the **absolute path of the object files** into the binary. At exit the binary writes `<that path>/<name>.gcda`. So `.gcda` files appear in the folder you compiled in, not in the source folder and not in the current directory.

An out-of-tree build (`mkdir /app/x-build && cd /app/x-build && ../x/configure`) looks tidy, but it puts the `.gcda` files in `/app/x-build`. A grader that scans `/app/x` finds none.

## Gotchas

- Build **inside** the folder the task names. For SQLite: `cd /app/sqlite && ./configure --gcov && make`. If you must use a separate build folder, create it **under** the named folder (`/app/sqlite/build`), because the grader walks subfolders.
- `GCOV_PREFIX` moves where `.gcda` files are written. Leave it unset.
- `make install` copies the binary to `/usr/local/bin`. A distro binary earlier on PATH can still win. Check with `which -a <name>`.
- `.gcda` files do not exist until the program has run once. `.gcno` files (written at build time) are not the same thing.
- An extracted tarball may unpack to a different folder name than the task needs (SQLite unpacks to `sqlite/`). Extract in `/app` and check `ls /app`.
- Some source trees need `tclsh` or other tools to generate code. Install them first: `apt-get install -y gcc make tcl`. If `apt-get` hangs, see the apt hints in your other skills; do not wait on it.
- The image may have no `python3`, `xxd` or `ss`. Use `ls`, `find` and `file` to check.

## Steps

- [ ] 1. Read the task. Note the exact folder (`/app/<name>`) and the command name that must be on PATH.
- [ ] 2. Unpack the source into that folder. Verify the checksum if the task gives one.
- [ ] 3. Configure and build **in that folder**, with the project's own gcov option (`./configure --help | grep -i -E 'gcov|coverage'`). If it has none, use `CFLAGS="--coverage" LDFLAGS="--coverage"`.
- [ ] 4. Install, or put the binary on PATH: `make install`. Then `hash -r; which -a <name>`; the first line must be your build.
- [ ] 5. Run it once: `<name> --version`, then a real command.
- [ ] 6. Grader check: `find /app/<name> -name '*.gcda' | head`. It must list files. If empty, you built in the wrong folder: rebuild in the right one.
