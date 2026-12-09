---
description: Run the repo's definition of done (Rust tests, clippy, Python compile and lint) and report real results
allowed-tools: Bash, Read, Grep, Glob
---

Run the checks from AGENTS.md "Definition of done" and report the real output. Do not edit any file and do not commit.

1. `cargo test --workspace`
2. `cargo clippy --workspace --all-targets`
3. `readmission-analysis/.venv/bin/python -m py_compile readmission-analysis/*.py` (compile check of the analysis scripts)
4. `ruff check readmission-analysis scripts` if `ruff` is installed (say so if it is not)

Then summarise: what passed, what failed (with the first error lines), and which AGENTS.md items cannot be checked automatically (hot-path benchmark if the parser changed; docs updated). If the Rust parser's hot path was touched, remind the owner to run `cargo bench --bench parse` before and after.
