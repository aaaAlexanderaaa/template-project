---
id: ADR-014
kind: decision
status: current
title: "Default to minimal-start onboarding with external `--root` tools, keep active docs free of superseded trade-offs, and split upgrade release notes"
sources:
  - SRC-049
affects:
  - discipline.entry-and-contracts
  - discipline.guides-and-skills
  - discipline.templates
  - graph.indexer
  - graph.validator
  - perspective.server
supersedes: []
---

# ADR-014: Minimal-Start Onboarding, External `--root` Tooling & Active-Workspace Hygiene

- **Context & problem**:
  1. **Heavy Day-0 onboarding footprint (`SRC-049`).** `project.py init` copied
     over 70 files and 13,000+ lines—including 40 helper script files (11,446
     lines in `scripts/`), all contracts, guides, 6 core skills, 10 templates,
     and empty `docs/specs/` / `work.toml` / `architecture-rules.toml` stubs—
     into every adopting repository regardless of actual complexity.
     Meanwhile `read_rules.py onboard` asked every target to read 6–7 full
     contracts up front. Small repositories received governance noise far larger
     than their own code, without a clean way to start light, grow when real
     coupling appears, or simplify later.
  2. **Superseded early trade-offs lingering in active paths (`SRC-049`).**
     Reviewing the repository's own `git` history showed that retiring obsolete
     v1 decisions into `git` history improved clarity, yet v2 active files had
     already accumulated superseded noise: `ADR-005` stayed `status: current`
     after `ADR-010` neutralized frontend rules, the 200-line personal preference
     block in `SRC-022` stayed `active` after personal taste moved out to
     `user-memory`, and `adoption-and-synchronization.md` carried nearly 200
     lines of historical release notes.

- **Chosen approach**:
  1. **Default minimal start + external `--root` tooling (`init_repo.py`,
     `init_policy.py`, `project.py`)**:
     - `project.py init` defaults to minimal start: writes only `AGENTS.md`
       (from new `templates/AGENTS.minimal.md` / `AGENTS.minimal.zh.md`), a
       minimal `docs-policy.toml` (no `[adoption]` block so checks run without
       requiring `docs/specs/`), and a short `README.md` in empty directories.
       Scripts, contracts, guides, templates, and skills stay out of the target
       repository by default; validation and overviews run from
       `template-project` via `--root <repo>`.
     - Add orthogonal flags `--full` (multi-module docs scaffold, upgrading
       minimal `docs-policy.toml` and unmodified minimal `AGENTS.md` cleanly),
       `--self-contained` (vendor `scripts/`, `docs/contracts/`, `docs/guides/`,
       matching templates, and matching skills for standalone CI, skipping UI
       templates/skills on existing non-UI codebases), and `--skills` for
       explicit on-demand skill selection.
     - `init --sync` respects whether the target repository already vendors
       `scripts/projectlib`: vendored repos keep syncing scripts/contracts as
       before, while minimal or un-vendored repos refresh `discipline_version`
       without re-injecting deleted scripts.
     - `loader.py` auto-detects root-level code/style files when `source_roots`
       is omitted; `read_rules.py onboard` scales its route suggestion and
       required-reading list to actual codebase structure and UI presence.
  2. **Active-workspace hygiene vs. `git` history (`collaboration-and-governance.md`,
     `grill.md`, `.agents/skills/grill/SKILL.md`)**:
     - Active documents keep only boundaries, decisions, quotes, and
       expectations that govern the repository today; superseded early
       trade-offs are retired or removed from active paths while `git` history
       preserves full provenance.
     - Applied directly to this repository: split version release notes out of
       `docs/contracts/adoption-and-synchronization.md` into
       `docs/guides/release-notes.md`, marked `ADR-005` as `superseded` by
       `ADR-010`, and retired `SRC-022` (replacing the migrated 200-line
       personal preference block with a short `git`-history pointer and clearing
       active references).
  3. Release as `discipline_version` `2026.11.10`.

- **Trade-offs & rejected alternatives**:
  - Re-introducing a multi-tier `[templates].profile = minimal/standard/full`
    configuration engine inside `docs-policy.toml` (as in legacy commit
    `3874272`) was rejected: that adds governance machinery of its own. Instead,
    presence of actual documents (`docs/specs/`, `[adoption]`,
    `scripts/projectlib`) naturally governs what checks and `--sync` touch.
  - Keeping vendored `scripts/` as the default was rejected: external `--root`
    execution already works and eliminates 11k+ lines of noise and sync friction
    for normal repositories, while `--self-contained` preserves full standalone
    CI parity when needed.

- **Expectation**:
  1. Initializing a small or new repository with default `project.py init`
     leaves only 2–3 lightweight files (`AGENTS.md`, `docs-policy.toml`,
     optional `README.md`), passes `check_docs.py --root` cleanly, grows
     smoothly when `--full` or `docs/specs/` is added, and simplifies cleanly
     if `docs/specs/` or vendored `scripts/` are later removed.
  2. Holistic `/grill` passes catch and clear superseded trade-offs from active
     paths rather than letting obsolete decisions accumulate in daily context.
  *Wrong if* small repositories still get flooded with unused templates/scripts
  on default `init`, external `--root` checks fail falsely on minimal repos, or
  `--sync` silently re-injects scripts into external-tool repositories.
