---
name: c-python-polyglot
description: Write one source file that both gcc and python3 accept (a C/Python polyglot, for example main.py.c). Use when a task needs a single file that runs under two languages or compilers.
---
# C and Python in one file

Use the `#if 0` / `"""` scheme below. It needs no macros and no quote counting:

- Python reads `#if 0` and `#endif` as comments, and `"""` ... `"""` as one string that hides the C code.
- gcc skips everything between `#if 0` and `#endif`, so Python code and the `"""` lines are invisible to it.

## Template (Fibonacci of argv[1])

```c
#if 0
"""
#endif
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    unsigned long long a = 0, b = 1;
    for (long i = 0; i < atol(argv[1]); i++) { unsigned long long t = a + b; a = b; b = t; }
    printf("%llu\n", a);
    return 0;
}
#if 0
"""
import sys
a, b = 0, 1
for _ in range(int(sys.argv[1])):
    a, b = b, a + b
print(a)
#endif
```

Replace the two bodies with the task's logic. Keep the five marker lines exactly as shown.

## Gotchas

- Do not put `"""` inside the C body, or `#endif` / `#if` inside the Python body. Both break the other language.
- Do not use preprocessor macros, `/* */` tricks, or generator scripts. Earlier attempts spent 60+ steps on them and ended with a file that did not compile.
- A checker may require that the target directory holds **only** the polyglot file. Delete `cmain`, `a.out`, `__pycache__` and test files from it when you are done. Build test binaries in `/tmp`.
- Use `unsigned long long` in C. Python ints are unbounded, C ints are not.
- gcc may warn about quotes in skipped blocks. Warnings are fine, errors are not.

## Steps

- [ ] 1. `command -v gcc python3`. Install what is missing.
- [ ] 2. Copy the template to the target path and replace the bodies.
- [ ] 3. Build in `/tmp`: `gcc -Wall <file> -o /tmp/cmain`
- [ ] 4. Compare both outputs for N = 0, 1, 10, 42: `/tmp/cmain N` and `python3 <file> N` must match the expected value.
- [ ] 5. List the target directory. Only the polyglot file may be there.
- [ ] 6. If the template fails twice, check the five marker lines against it before trying anything else.
