---
id: perspective.server
domain: perspective-ui
kind: module-spec
summary: "Zero-dependency local HTTP service, safe TOML write-back mutators, HTML exporter, and `project.py` CLI router."
promise: "Serves local HTTP endpoints with strict CSRF validation, exports standalone HTML overviews, formats terminal status/context/trace output, and routes CLI commands including `init`."
owns:
  - "scripts/projectlib/server.py"
  - "scripts/projectlib/toml_writer.py"
  - "scripts/projectlib/cli_format.py"
  - "scripts/project.py"
depends_on:
  - graph.model
  - graph.indexer
  - graph.validator
  - graph.bootstrap
  - perspective.context-pack
sources:
  - SRC-016
---

# Local Perspective HTTP Server & `project.py` CLI

## 1. Purpose, Public Interface & Non-Goals

- **Public interface**: CLI `python3 scripts/project.py [--root DIR] {init,status,context,trace,check,serve,export-html,archive-milestone,mark-reviewed}` (accepting `--root` either before or after the subcommand), plus local HTTP routes (`/api/graph`, `/api/overview`, `/api/context`, `/api/diff`, `/api/tasks/*`, `/api/review/mark`, `/api/tests/run`).
- **Out of scope**: Authoring unapproved layout changes outside `docs/design/`, downstream file scaffolding internals (owned by `graph.bootstrap`), or auto-committing changes to Git.

## 2. Serving, CLI Routing & Write-Back Flow

```mermaid
flowchart LR
  CLI["project.py CLI (--root before or after subcommand)"] -->|init| Boot["graph.bootstrap (minimal default / --full / --self-contained / --sync)"]
  CLI -->|status / context / trace| Fmt["cli_format.py (blocked + ready sign-offs, domains, directory map)"]
  CLI -->|POST /api/*| CSRF{"Verify Origin & X-Project-Token"}
  CSRF -->|Invalid| Deny["HTTP 403 Reject"]
  CSRF -->|Valid| Write["Stage & Write TOML Safely (Preserve Extra Fields)"]
```

## 3. State Ownership, Hard Invariants & Forbidden Couplings

- **Headless CLI & Web Fallback**: `server.py` serves `scripts/projectlib/web/` when present and falls back to a clean built-in HTML summary when `web/` is omitted (for example in headless `--self-contained` CI copies). `cli_format.py` displays both `blocked_inbox` and `ready_inbox` in `project.py status` and clearly labels `retired` sources (`status = "retired"`) in `project.py trace` and `context`.
- **Safe TOML & Review State**: `toml_writer.py` preserves unknown keys and leading comments, refuses silent archive overwrite collisions without explicit merge/guard, validates task existence before mutating `sources.toml`, and records preset `blocker_options` picked in the web overview on the task (`selected_option`) rather than copying that option text into `docs/sources.toml`; text the owner selects or pastes as an answer in conversation may be recorded as a quote under the rule in `collaboration-and-governance.md`. `mark_review_anchor` updates `docs-policy.toml` (`review_anchor_sha`) when the Git working tree is clean and records uncommitted working-tree digests in `tmp/project-state.json`.
- **Forbidden couplings**: `shell=True` subprocess execution is banned; foreign `Origin` or missing `X-Project-Token` POST calls always return HTTP 403.

## 4. Entrypoints & Fitness Checks

- **CLI entrypoints**: `python3 scripts/project.py {init,status,context,trace,check,serve,export-html,archive-milestone,mark-reviewed}`.
- **Fitness checks**: `tests/test_project_cli_and_server.py`, `tests/test_read_rules_and_onboard.py`, `tests/test_discipline_transfer_and_consistency.py`, and `python3 scripts/check_docs.py --strict`.
