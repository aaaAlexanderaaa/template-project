---
doc_type: guide
status: current
authority: guidance
---

# Onboarding & Incremental Synchronization Guide

Use this playbook when starting a new project from `template-project`, adopting
the discipline into an existing repository, or upgrading an older checkout to
the current `discipline_version` declared in `docs-policy.toml`.

## 1. Copyable Prompt for External Projects

```text
Learn the engineering discipline from /path/to/template-project:
1. Run `python3 /path/to/template-project/scripts/read_rules.py onboard --target .`
   to inventory this repository's current layout, LOC, UI files, instructions, and git state.
2. Read the required contracts listed by the command (keeping reading proportional
   to the repository's actual structure and surfaces).
3. Compare each practice against this repository's concrete facts and current
   maturity stage (`prototype`, `usable`, or `stable`), and check any supplied
   personal user-memory onboarding file (keeping private paths out of git).
4. Start light with only the files that serve real work today (minimal `AGENTS.md`
   + `docs-policy.toml`, keeping scripts external via `--root`), asking first
   before vendoring scripts (`--self-contained`), enabling blocking CI gates,
   or editing product code.
```

## 2. Three Adoption Paths

### Path A — Brand-New Project (Minimal Start by Default)

1. Ensure Git is initialized in your new repository directory.
2. From `template-project`, run:
   ```bash
   python3 scripts/project.py init --target /path/to/new-repo --name "<Project Name>" --stage prototype --lang en
   # Or Chinese starter docs:
   python3 scripts/project.py init --target /path/to/new-repo --name "<项目名称>" --stage prototype --lang zh
   ```
   This writes only `AGENTS.md`, a minimal `docs-policy.toml`, and a short
   `README.md`—no vendored `scripts/`, no empty `docs/specs/`, and no unused
   skills. Run checks anytime from `template-project` with `--root`:
   ```bash
   python3 /path/to/template-project/scripts/check_docs.py --root /path/to/new-repo
   python3 /path/to/template-project/scripts/project.py --root /path/to/new-repo status
   python3 /path/to/template-project/scripts/read_rules.py --root /path/to/new-repo prepare --concern architecture
   ```
3. When the project grows multiple coupled modules or cross-session decision
   history, expand cleanly with `--full` (existing project name, language, and
   stage in `docs-policy.toml` are preserved automatically). Add
   `--self-contained` only if standalone CI needs headless local checker scripts
   (add `--with-web` only if the target repo also needs offline local web UI
   assets):
   ```bash
   python3 scripts/project.py init --target /path/to/repo --full
   # Standalone CI with headless checker scripts, contracts, templates, and matching skills:
   python3 scripts/project.py init --target /path/to/repo --full --self-contained
   ```

### Path B — Existing Codebase (Small Scripts to 100k+ LOC Multi-Subsystem Repos)

1. Verify `git status` is clean (or commit baseline files before adding
   governance files).
2. Run `python3 <template>/scripts/read_rules.py onboard --target .` and read
   the listed required contracts to inspect Day-0 directory LOC, oversized
   files, UI presence, and catch-all buckets.
3. Choose the matching initialization footprint:
   - **Compact or single-module codebase**: Run
     `python3 <template>/scripts/project.py init --target . --name "<Project Name>" --lang zh`
     to add only `AGENTS.md` and minimal `docs-policy.toml` (with detected
     `source_roots`), keeping `scripts/` external via `--root`.
   - **Multi-directory or complex codebase**: Run
     `python3 <template>/scripts/project.py init --target . --name "<Project Name>" --full --lang zh`
     (adding `--self-contained` only when standalone CI needs local scripts).
     `--full` sets `[adoption] stage = "observed"` and populates detected
     `source_roots` while leaving Day-0 task `specs = []`. Run
     `python3 <template>/scripts/project.py --root . status` to inspect modules,
     group directories into bounded domains under `docs/specs/`, and tighten
     `[adoption] stage` to `"adopted"` once ownership globs cover active roots.
   - **Cloned or copied `template-project` checkout**: Running `project.py init`
     automatically sanitizes internal template domains, ADRs, and example stubs
     while keeping self-contained tools clean.
   - **Simplifying later**: If a codebase is refactored into a simpler shape,
     remove obsolete specs, superseded early trade-offs, or vendored `scripts/`
     / `docs/contracts/` / `docs/guides/` directly; external `--root` checks
     and `--sync` adapt cleanly without re-injecting deleted files.

### Path C — Upgrading an Older `template-project` Checkout

1. Run `python3 <template>/scripts/read_rules.py onboard --target <repo>` to see
   the `discipline_version` delta and whether scripts are external or vendored.
2. Run `python3 <template>/scripts/project.py init --target <repo> --sync --dry-run`
   to preview planned file updates, then run without `--dry-run` to apply them.
   What it refreshes, preserves, and prints is defined once in
   `docs/contracts/adoption-and-synchronization.md#incremental-version-sync`.
   (Pass `--self-contained` with `--sync` only if you want to add or refresh
   vendored scripts into an external-tool repo.)
3. Merge new or rewritten rules from the printed starter `AGENTS` file, fix any
   hardcoded `discipline_version` lines it lists, and apply relevant entries in
   `docs/guides/release-notes.md` (local copy or in `template-project`).
4. If the repository still has legacy v1 long-form document templates, move them
   to `archive/` instead of keeping them in active paths.
