---
id: perspective.server
domain: perspective-ui
kind: module-spec
summary: "Zero-dependency local HTTP service, safe TOML write-back mutators, HTML exporter, and `project.py` CLI including minimal-default / `--full` / `--self-contained` downstream `init`."
promise: "Initializes downstream repositories cleanly (minimal start + external `--root` tools by default, `--full` multi-module docs and `--self-contained` vendoring on demand) and serves local HTTP endpoints with strict CSRF validation and safe TOML writes."
owns:
  - "scripts/projectlib/server.py"
  - "scripts/projectlib/toml_writer.py"
  - "scripts/projectlib/cli_format.py"
  - "scripts/projectlib/init_policy.py"
  - "scripts/projectlib/init_repo.py"
  - "scripts/projectlib/checkout_sanitizer.py"
  - "scripts/project.py"
depends_on:
  - graph.model
  - graph.indexer
  - graph.validator
  - perspective.context-pack
sources:
  - SRC-016
---

# Local Perspective HTTP Server & `project.py` CLI

## 1. Purpose, Public Interface & Non-Goals

- **Public interface**: CLI `python3 scripts/project.py {init,status,context,trace,check,serve,export-html,archive-milestone,mark-reviewed}`, plus local HTTP routes (`/api/graph`, `/api/overview`, `/api/context`, `/api/diff`, `/api/tasks/*`, `/api/review/mark`, `/api/tests/run`).
- **Out of scope**: Authoring unapproved layout changes outside `docs/design/` or auto-committing changes to Git.

## 2. Initialization, Serving & Write-Back Flow

```mermaid
flowchart LR
  CLI["project.py CLI"] -->|init| Bootstrap["Copy Contracts, Guides, Skills, Starters, Approved web/, src/ & tests/test_smoke.py"]
  CLI -->|POST /api/*| CSRF{"Verify Origin & X-Project-Token"}
  CSRF -->|Invalid| Deny["HTTP 403 Reject"]
  CSRF -->|Valid| Write["Stage & Write TOML Safely (Preserve Extra Fields)"]
```

## 3. State Ownership, Hard Invariants & Forbidden Couplings

- **Minimal-Default `init`, Growth Flags & Sanitizer Guarantee**: By default `project.py init` starts light (minimal `AGENTS.md` + minimal `docs-policy.toml`, plus a short `README.md` in empty dirs) and keeps `scripts/` external via `--root`. Passing `--full` scaffolds multi-module docs (`ARCHITECTURE.md`, `docs/README.md`, `docs/sources.toml`, `docs/work.toml`, `architecture-rules.toml`, plus `example` stubs on empty targets or `[adoption] stage = "observed"` with `specs = []` on existing codebases) and smoothly upgrades unmodified minimal files. Passing `--self-contained` copies `scripts/` (including `web/` UI assets with `server.py` fallback), `docs/contracts/`, `docs/guides/`, and matching templates/skills (omitting frontend templates/skills on existing non-UI codebases unless overridden via `--skills`). When run against a cloned or copied template checkout whose remote is not `template-project`, `checkout_sanitizer.py` removes internal template domains, ADRs, `DESIGN.md`/`perspective-web` designs, archives, and example code while writing clean target-language starters. `init --sync` implements the upgrade path defined in [adoption-and-synchronization.md](../../contracts/adoption-and-synchronization.md#3-incremental-discipline_version-upgrades), refreshing vendored scripts only when already present or `--self-contained` is passed, and `cli_format.py` clearly labels `retired` sources (`status = "retired"`) in `project.py trace` and `context`.
- **Safe TOML & Review State**: `toml_writer.py` preserves unknown keys and leading comments, refuses silent archive overwrite collisions without explicit merge/guard, validates task existence before mutating `sources.toml`, and records preset `blocker_options` picked in the web overview on the task (`selected_option`) rather than copying that option text into `docs/sources.toml`; text the owner selects or pastes as an answer in conversation may be recorded as a quote under the rule in `collaboration-and-governance.md`. `mark_review_anchor` updates `docs-policy.toml` (`review_anchor_sha`) when the Git working tree is clean and records uncommitted working-tree digests in `tmp/project-state.json`.
- **Forbidden couplings**: `shell=True` subprocess execution is banned; foreign `Origin` or missing `X-Project-Token` POST calls always return HTTP 403.

## 4. Entrypoints & Fitness Checks

- **CLI entrypoints**: `python3 scripts/project.py {init,status,context,trace,check,serve,export-html,archive-milestone,mark-reviewed}`.
- **Fitness checks**: `tests/test_project_cli_and_server.py`, `tests/test_read_rules_and_onboard.py`, `tests/test_discipline_transfer_and_consistency.py`, and `python3 scripts/check_docs.py --strict`.
