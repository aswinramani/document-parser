# C-CDA Parser

A Rust parser for the Problems section (LOINC 11450-4) of C-CDA clinical documents, crate `clinical-document-parser`, built on `quick-xml`. It currently converts the parsed section to FHIR R4 `Condition` resources, and it is exposed to AI agents through an MCP server.

Sample documents were taken from https://github.com/HL7/C-CDA-Examples. All fixtures are published examples or synthetic data. No real patient data (PHI) is used.

## Status

| Area | State |
|---|---|
| Problems section (11450-4) parsing | In progress (lenient and malformed input covered by tests) |
| FHIR R4 conversion (Problems → `Condition`) | In progress: types and shared mapping helpers done, Problems conversion (`src/fhir/problems.rs`) not written yet |
| MCP server | One tool: `parse_problems` |
| Readmission analysis (ML study) | Python, separate from the Rust workspace, see [`readmission-analysis/`](readmission-analysis/README.md) |

## Layout

```
document-parser/
├── Cargo.toml             ← workspace root and manifest of the parser crate
├── src/
│   ├── main.rs            ← entry point, runs the parser against sample-documents/problems/
│   ├── parser/            ← C-CDA parser using quick-xml
│   ├── utils/             ← data model structs (also exported as TypeScript types via ts-rs)
│   └── fhir/              ← FHIR R4 types (datatypes, condition), mapping helpers, Problems conversion (in progress)
├── mcp-server/            ← separate crate: exposes the parser to AI agents as an MCP tool
├── tests/
│   ├── problems/          ← parser integration tests (golden, malformed input, unit)
│   └── fhir/              ← FHIR types and mapping helper tests
├── benches/               ← Criterion benchmark (`parse`)
├── examples/              ← soak, trace and profile drivers
├── sample-documents/      ← C-CDA fixtures (problems/, lenient/, malformed/), expected FHIR JSON (fhir/)
├── scripts/               ← Python generator for large synthetic C-CDA documents
├── readmission-analysis/  ← Python 30-day readmission analysis (Polars, scikit-learn, PyTorch), not part of the Rust workspace
├── .claude/               ← review agents and the /check command for Claude Code
├── AGENTS.md              ← rules for AI coding agents (CLAUDE.md imports it)
└── .github/
    ├── workflows/         ← CI, see the CI section below
    └── dependabot.yml     ← see the Dependabot section below
```

## Running

```
cargo build --workspace
cargo run                                  # parse every file in sample-documents/problems/
cargo test --workspace
cargo clippy --workspace --all-targets     # must stay clean
cargo run --example trace                  # parse one file with tracing output
```

TypeScript types for the data model are exported by `ts-rs` to `../patient-data-viewer/src/types` (set in `.cargo/config.toml`) when the tests run. `bindings/` is gitignored.

## Benchmarks

Benchmark inputs (100 KB to 500 MB) are generated, not committed. `sample-documents/generated/` is gitignored. Create them with `scripts/generate_samples.py` (see `.github/workflows/benchmark.yml` for the exact commands and sizes), then:

```
cargo bench --bench parse
```

If you change the parser's hot path, run the benchmark before and after the change and compare.

## MCP server

`mcp-server/` is a small separate crate that lets AI agents call the parser as a tool through the Model Context Protocol over stdio. It has one tool: `parse_problems(path)`, which returns the parsed Problems section as JSON. Once the FHIR conversion exists, it will return FHIR `Condition` JSON instead.

```
cargo build -p clinical-document-mcp
```

`.mcp.json` registers the server with Claude Code for this project. Build the binary first and approve the server on first use. `claude mcp list` should then show it as connected. To try the tool without an agent:

```
npx @modelcontextprotocol/inspector --cli ./target/debug/clinical-document-mcp --method tools/list
npx @modelcontextprotocol/inspector --cli ./target/debug/clinical-document-mcp --method tools/call --tool-name parse_problems --tool-arg path=sample-documents/problems/activeProblem.xml
```

Known gap: tool failures currently come back as ordinary text instead of MCP tool errors.

## Readmission analysis

`readmission-analysis/` holds the Python analysis for the Hospital Readmission Prediction study. It predicts 30-day readmission from Synthea CSVs, which live outside this repo in `../synthea-data/`. It does not use the Rust parser yet. Setup, the order of the scripts, the settings (`READMISSION_RUN`, `READMISSION_BATCHES`, `SYNTHEA_DATA`) and the label definition are in [its README](readmission-analysis/README.md). Only the scripts and `results/` (small tables and figures) are committed.

## Working with AI agents

[`AGENTS.md`](AGENTS.md) has the rules. The main one: the owner writes Rust by hand to learn the language. Agents show, explain and review Rust code, and edit `.rs` files only when the owner asks, one small step at a time. The owner decides when to run the review agents.

`.claude/` contains:
- **agents** (all read-only): `rust-reviewer`, `rust-idioms-reviewer`, `fhir-mapping-verifier`, `ml-pipeline-reviewer`, `report-fact-checker`, `originality-checker`
- **`/check`**: runs the definition of done (Rust tests, clippy, and the Python compile and lint checks) and reports the results

`.claude/settings.local.json` holds personal settings and is not committed.

## Performance

All published numbers come from a GitHub Linux runner (`ubuntu-latest`), produced by `benchmark.yml` on every merge to `main`. Results on shared runners vary by 10 to 30 percent between runs, so use them to follow the trend and catch large regressions. They are not exact figures.

**Available now:** Criterion parse benchmarks (100 KB, 1 MB, 5 MB, 10 MB, 25 MB and 50 MB documents, parsed from memory and from a path), with a trend chart updated on every merge to `main`: [aswinramani.github.io/document-parser/dev/bench](https://aswinramani.github.io/document-parser/dev/bench/).

**Coming once the CI jobs exist** (not published yet, to avoid quoting numbers from a different machine):
- steady load at 200 documents/s (errors, latency percentiles, memory, CPU)
- burst and capacity behaviour
- large documents (50 MB and 500 MB): parse time and peak memory

Known property, already measured locally: peak memory is about twice the input size. XML is read event by event, but the whole parse result stays in memory.

## CI

| Workflow | Runs on | What it does |
|---|---|---|
| `rust-static-analysis.yml` | push to `main`/`feat/**`/`fix/**`/`chore/**`/`dependabot/**`, PRs to `main`, weekly | `cargo clippy --workspace`, then CodeQL analysis for Rust |
| `clinical-doc-processing-tests.yml` | push to `main`/`feat/**`/`fix/**`/`chore/**`/`dependabot/**`, PRs to `main` | `cargo test --workspace`: unit tests (`src/`), the parser integration tests (`tests/problems/`), the FHIR type and mapping helper tests (`tests/fhir/`), and the MCP crate |
| `python-static-analysis.yml` | same triggers as `rust-static-analysis.yml` | installs deps with `uv`, compiles and lints `scripts/` with `ruff`, then CodeQL analysis for Python. `readmission-analysis/` is not checked in CI yet (use `/check` locally) |
| `benchmark.yml` | push to `main`, manual | generates the benchmark inputs with `scripts/generate_samples.py`, runs Criterion and stores the results on the `gh-pages` branch (trend chart). Nothing is committed to `main` |

## Dependabot

Weekly dependency update PRs (at most 3 open at a time per ecosystem), configured in `.github/dependabot.yml`:
- **cargo**: repo root (`Cargo.toml`)
- **pip**: `scripts/` (`requirements.txt`)
- **github-actions**: the workflow files themselves
