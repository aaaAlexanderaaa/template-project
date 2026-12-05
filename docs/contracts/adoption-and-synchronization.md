---
doc_type: contract
status: current
authority: normative
---

# External Learning, Onboarding & Version Synchronization

<!-- required-reading: read-before-judgment -->
## 1. External Learning (`"Learn From template-project"`)

When asked in another repository to learn or adopt practices from
`template-project`:

1. **Inventory target facts first**: Run
   `python3 <template-path>/scripts/read_rules.py onboard --target <target-repo>`
   to inspect existing instructions, Git cleanliness, directory layout, LOC,
   oversized files, UI/CSS presence, and any prior `discipline_version`.
2. **Read only the contracts triggered by target facts**: Open `AGENTS.md`,
   `docs/README.md#language-standard`, and `adoption-and-synchronization.md`
   first, adding architecture, governance, verification, information, or
   frontend contracts only when the target repository's real complexity or
   surfaces call for them (listed by `read_rules.py onboard`).
3. **Evaluate by concrete repository facts**: Classify each practice as:
   - *Applies & already covered locally* (cite existing local file/mechanism);
   - *Applies & needs adoption* (adapt to the target's complexity and `stage`); or
   - *Not applicable* (cite the concrete repository fact, e.g. single-script CLI
     with zero HTML/CSS surfaces).
4. **Write settled judgments to disk without injecting noise**: Start with only
   the files that serve real work today (by default a minimal `AGENTS.md` and
   minimal `docs-policy.toml`, keeping `scripts/` external via `--root`). Ask
   for confirmation before copying vendored scripts, enabling blocking CI gates,
   or modifying product code. Keep private personal-memory paths out of public
   repository commits.
<!-- /required-reading: read-before-judgment -->

<!-- required-reading: existing-directory-safety -->
## 2. Minimal-First Onboarding, Growth & Pruning

Governance structure must match the project's real complexity as it grows or
simplifies—never copy 11k+ lines of helper scripts or empty multi-module
scaffolding into a small repository on Day 0:

- **Default minimal start (`project.py init --target <repo>`)**:
  - Writes only `AGENTS.md` (from `templates/AGENTS.minimal*.md`), a minimal
    `docs-policy.toml` (`identity = "product"`, `name`, `language`,
    `default_stage`, plus detected `source_roots` on existing codebases, without
    an `[adoption]` block), and a short `README.md` if the directory is empty.
  - Does **not** copy `scripts/`, `docs/contracts/`, `docs/guides/`,
    `templates/`, unused skills, or empty `docs/specs/` / `work.toml` files.
  - Validation, overviews, and rule preparation run cleanly from
    `template-project` via `--root` (accepted either before or after the
    subcommand):
    `python3 <template>/scripts/check_docs.py --root <repo>`,
    `python3 <template>/scripts/project.py --root <repo> status`, and
    `python3 <template>/scripts/read_rules.py --root <repo> prepare --concern <topic>`
    (which automatically reads missing shared contracts from `template-project`).
- **Growing into multi-module structure (`--full`)**:
  - When cross-session forgetfulness, multi-module coupling, or parallel tasks
    appear, add `ARCHITECTURE.md`, `docs/sources.toml`, `docs/decisions/`,
    `docs/specs/`, or `docs/work.toml` incrementally—or run
    `python3 <template>/scripts/project.py init --target <repo> --full`
    (existing `name`, `language`, and `default_stage` in `docs-policy.toml` are
    preserved automatically unless overridden).
  - On existing non-empty repositories, ensure Git is initialized and clean
    first; `--full` automatically sets `[adoption] stage = "observed"` so gaps
    report as advisories without breaking CI until module specs cover active
    source roots.
- **Standalone CI / self-contained distribution (`--self-contained`, `--with-web` & `--skills`)**:
  - Pass `--self-contained` only when a repository must run checks independently
    without a sibling `template-project` checkout. It copies headless checker
    `scripts/` (omitting the 5k-line local `web/` UI assets by default—add
    `--with-web` only when offline local web serving is needed inside the target
    repo), `docs/contracts/`, `docs/guides/`, `templates/`, and matching skills
    (omitting frontend templates and skills on existing non-UI codebases unless
    overridden with `--skills all`).
  - Pass `--skills <names|auto|all|none>` to copy complete skill directories on
    demand without vendoring `scripts/`.
- **Simplifying back after refactoring**:
  - When a repository simplifies its architecture and removes obsolete
    `docs/specs/` or `[adoption]` rules, or deletes vendored `scripts/`,
    `docs/contracts/`, or `docs/guides/` to switch back to external `--root`
    tooling, checks adapt automatically without errors and `--sync` never
    re-injects deleted files.
- **Language boundary (`--lang zh`)**:
  - Project-authored entrypoints and templates (`AGENTS.md`, `ARCHITECTURE.md`,
    `docs/README.md`, starter templates, `docs/specs/`, `docs/sources.toml`,
    `docs/work.toml`), directory overview labels, and CLI output use plain
    Chinese, while shared normative contracts under `docs/contracts/` and
    playbooks under `docs/guides/` remain canonical English originals unless
    locally adapted.
<!-- /required-reading: existing-directory-safety -->

<!-- required-reading: incremental-version-sync -->
## 3. Incremental `discipline_version` Upgrades

Each release of `template-project` declares `discipline_version` in
`docs-policy.toml`; no other file repeats the number. To upgrade an
already-adopted repository:

1. Run `python3 <template>/scripts/read_rules.py onboard --target <repo>` to
   compare the target's `discipline_version` with the template's.
2. Run `python3 <template>/scripts/project.py init --target <repo> --sync`
   (pass `--dry-run` first to preview planned creations and updates without modifying files).
   This is the only definition of what the command does:
   - **Always updated in `docs-policy.toml`**: `discipline_version` (set to the
     template's) and `identity = "template"` switched to `"product"`. Stage,
     budgets, collaboration mode, and every other setting stay as they are.
   - **Refreshed selectively only where local template copies already exist
     (or when `--self-contained` / `--with-web` is explicitly passed)**:
     `scripts/` (with `web/` included only if already present or `--with-web`
     is passed), template-managed `docs/contracts/*.md` and `docs/guides/*.md`
     (refreshing the full folder set when its template `README.md` index is
     kept alongside template files so new release files like `release-notes.md`
     arrive without broken links, or per-file when kept standalone), matching
     `templates/*` files already present in the target repository (leaving
     product-owned `templates/` or `docs/guides/` files untouched and never
     re-injecting deleted standalone files), and any known
     `.agents/skills/<name>/` directories already installed (plus missing tool
     entries in `harness_paths` when scripts are vendored).
   - **Never touched**: `AGENTS.md`, `README.md`, `ARCHITECTURE.md`,
     `docs/README.md`, `docs/specs/**`, `docs/design/**`, `docs/decisions/**`,
     `docs/sources.toml`, `docs/work.toml`, and `architecture-rules.toml`.
   - **Printed**: the full paths of the matching starter `AGENTS` template
     (`AGENTS.minimal*.md` for minimal repos, `AGENTS*.md` for full repos),
     `docs-readme` (when full), `docs/guides/release-notes.md`, any obsolete
     `startup_disclaimers` severity key still in `docs-policy.toml`, and every
     Markdown line that still hardcodes `discipline_version` (outside
     `docs/decisions/` and archives, including configured `[layout].doc_roots`).
3. Merge new or rewritten rules from the printed starter template into the
   project's `AGENTS.md`, and replace any hardcoded version with a pointer to
   `docs-policy.toml` (`check_docs.py` reports remaining copies as errors).
4. Read every entry newer than your prior version in
   `docs/guides/release-notes.md` (local or in `template-project`) and apply the
   ones that fit the project.
<!-- /required-reading: incremental-version-sync -->

## 4. Release Notes

Version-by-version upgrade notes live in `docs/guides/release-notes.md` (local
or in `template-project`) so this contract stays focused on active onboarding
and synchronization rules.
