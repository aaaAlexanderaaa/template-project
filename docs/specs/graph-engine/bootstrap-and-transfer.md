---
id: graph.bootstrap
domain: graph-engine
kind: module-spec
summary: "Downstream repository initialization (`project.py init`), version sync (`--sync`), policy TOML helpers, and copied-checkout sanitizer."
promise: "Initializes and upgrades downstream product repositories cleanly—minimal start with external `--root` tools by default, `--full` multi-module docs, headless `--self-contained` CLI vendoring (`--with-web` opt-in), and on-demand `--skills`—without leaking template-project internals."
owns:
  - "scripts/projectlib/init_policy.py"
  - "scripts/projectlib/init_assets.py"
  - "scripts/projectlib/init_repo.py"
  - "scripts/projectlib/checkout_sanitizer.py"
depends_on:
  - graph.model
  - graph.indexer
  - graph.validator
sources:
  - SRC-002
  - SRC-003
---

# Downstream Bootstrap, Sync & Copied-Checkout Sanitizer

## 1. Purpose, Public Interface & Non-Goals

- **Public interface**: `run_init_command(template_root, target, name, stage, lang, sync, full, self_contained, with_web, skills, dry_run=False)` invoked by `scripts/project.py init`.
- **Out of scope**: Running HTTP servers (`perspective.server`) or modifying the upstream `template-project` repository itself.

## 2. Bootstrap & Sync Flow

```mermaid
flowchart LR
  Init["project.py init"] --> Mode{"Flags & Existing Repo State"}
  Mode -->|Default| Min["Write AGENTS.minimal + minimal docs-policy.toml (+ short README on empty dir)"]
  Mode -->|--full| Full["Add ARCHITECTURE.md, docs/README.md, sources.toml, work.toml (preserve name/lang/stage)"]
  Mode -->|--self-contained| Vendor["Copy headless checker scripts/, contracts/, guides/, matching templates & skills (+ web/ only with --with-web)"]
  Mode -->|--sync| Sync["Update discipline_version & refresh only local vendored copies already present"]
```

## 3. State Ownership, Hard Invariants & Forbidden Couplings

- **Preserve existing project identity and custom policy settings on growth**: When upgrading a minimal repository with `--full` or `--self-contained`, keep existing `name` (falling back to `ARCHITECTURE.md` frontmatter when absent), `language`, `default_stage`, `[budgets]`, `[commands]`, `[collaboration]` (including `review_anchor_sha`), `[layout].doc_roots`, and `[layout].harness_paths` unless explicitly overridden on the CLI, and warn when a customized `AGENTS.md` is preserved.
- **No unwanted file creation or re-injection on `--sync`**: Without explicit `--self-contained` or `--with-web`, `--sync` never creates or modifies project-owned files (`AGENTS.md`, `README.md`, `ARCHITECTURE.md`, `docs/README.md`, `docs/sources.toml`, `docs/work.toml`) and refreshes only local template copies already present (full folder set for template-managed `docs/contracts/` or `docs/guides/` mirrors that retain `README.md` so new release files arrive without broken links; per-file for standalone contracts/guides and `templates/`; per-skill for installed `.agents/skills/<name>/`; per-folder for `scripts/projectlib` and `scripts/projectlib/web`), leaving product-owned `templates/` or `docs/guides/` files untouched.
- **Full skill directory copy & template domain isolation**: Skills are copied as complete directories (including `references/`) rather than `SKILL.md` alone; `checkout_sanitizer.py` removes all template-only domains, ADRs, designs, examples, and tests when sanitizing a copied template checkout, and strips internal `# Anchors:` lines from copied scripts.
- **Forbidden couplings**: Must never import `http.server` or `projectlib.server` (enforced by `architecture-rules.toml`) and must refuse to overwrite the upstream `template-project` checkout itself.

## 4. Entrypoints & Fitness Checks

- **CLI entrypoint**: `python3 scripts/project.py init [--target DIR] [--full] [--self-contained] [--with-web] [--skills ...] [--sync] [--dry-run]`.
- **Fitness checks**: `tests/test_project_cli_and_server.py`, `tests/test_read_rules_and_onboard.py`, `tests/test_discipline_transfer_and_consistency.py`, and `python3 scripts/check_docs.py --strict`.
