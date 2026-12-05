---
doc_type: guide
status: current
authority: guidance
---

# Release Notes for Upgrading Projects

Newest first. When upgrading an adopting repository (`python3 <template>/scripts/project.py init --target <repo> --sync`), read every entry newer than the repository's prior `discipline_version` and apply the items that fit.

- **2026.12.1**
  - Added `--dry-run` to `project.py init` (including `--sync --dry-run`) to preview planned file creations, updates, and cleanups without modifying the target repository (`scripts/project.py`, `scripts/projectlib/init_repo.py`, `init_assets.py`, `init_policy.py`), plus a unit test capping every `.agents/skills/*/SKILL.md` at 24,000 bytes.
  - Updated `docs/guides/grill.md`, `templates/independent-review*.md`, and `docs/contracts/delivery-and-verification.md`: unfamiliar-reader reviews start with a 2–5 sentence restatement before reading source files; added a code-to-spec and intent-alignment angle checking live code against spec promises across four concrete gaps; required marking timed-out or failed parallel reviewers as `not run`; added evidence-backed response and oscillation-stop rules for review follow-ups; tightened current-turn verification, honest boundaries for hard-to-reproduce defects, and a stop-and-reassess trigger after three failed fix attempts.
  - Added an optional pre-build boundary check for complex or multi-module features in `.agents/skills/problem-framing/SKILL.md`.
  - Replaced stacked negative wording and literal Chinese translations across `AGENTS.md`, `templates/AGENTS*.md`, `README_CN.md`, contracts, and skills, and moved the superseded `docs/evaluations/behavioral-scenarios-2026-11.md` log to `archive/`.

- **2026.11.11**
  - Corrected an expectation violation in `docs/contracts/frontend-and-visual-discipline.md` and `.agents/skills/frontend-design-engineering/SKILL.md`: limit `text-wrap: balance` to Latin headings and avoid balancing CJK headings where short 2–4 character words split awkwardly.
  - Added three live-browser frontend engineering safeguards across `frontend-and-visual-discipline.md` and `frontend-design-engineering/SKILL.md`: local horizontal container scrolling with sticky lane/column headers for wide timelines and dense matrices; explicit error/retry states, lightweight manifest cold-reload persistence, and clear/downgrade sync tombstones for lazy chunks and mutable state; and fresh-port/clean-cache browser checks covering cold reload and Back/Forward query cleanup.
  - Added a concise **High-Concurrency Fan-Out Baseline** in `docs/contracts/delivery-and-verification.md` (single-slice probe, exclusive file or `git worktree` isolation, deterministic structural guards, and post-expansion blind review to contain multi-agent drift) and added a real-reuse extraction rule (`>= 2` real consumers; prune zero-consumer abstraction shells in reviews) in `docs/contracts/architecture-and-modularity.md`.
  - Updated `docs/guides/grill.md`, `.agents/skills/grill/SKILL.md`, `scripts/project.py`, `scripts/projectlib/server.py`, `scripts/projectlib/briefing_pack.py`, and `scripts/projectlib/cli_format.py`: `mark-reviewed` now explicitly reports when a dirty working tree writes only temporary state (`tmp/project-state.json`) instead of `docs-policy.toml`, and `project.py status` appends the latest dated review record next to review accumulation.

- **2026.11.10**
  - Made `project.py init` start minimal with external `--root` tools by default (`AGENTS.md` + minimal `docs-policy.toml`, plus a short `README.md` in empty directories) instead of copying `scripts/`, `docs/contracts/`, `docs/guides/`, templates, and all skills into every repository. Use `--full` for multi-module docs scaffolding (preserving existing `name`, `language`, and `default_stage`), `--self-contained` for headless checker scripts in standalone CI (`--with-web` opt-in for local web UI assets), and `--skills` for explicit full-directory skill copies.
  - `project.py init --sync` now refreshes only local copies already present (`scripts/`, `web/`, `docs/contracts/`, `docs/guides/`, `templates/`, and installed `.agents/skills/<name>/`) without re-injecting deleted files.
  - `project.py` and `read_rules.py` accept `--root` both before and after subcommands; `read_rules.py prepare` falls back automatically to `template-project` contracts when external repos omit local copies, includes `stage-rigor`, `environment-aware-review`, and `data-metric-provenance` under `verification`, and removes the unused SHA-256 `read --digest` ceremony.
  - `read_rules.py onboard` scales its route recommendation and required-reading list strictly by actual codebase structure and UI presence (without inflating back to 7 contracts on minimal adopted repos); `loader.py` auto-detects root-level source files; `prose_checks.py` removes template-private jargon lists and makes `incomplete_spec_structure` reminder-only (`spec_structure_reminder`); `cli_format.py` shows `ready_inbox` tasks in `project.py status`.
  - Codified active-workspace hygiene across `collaboration-and-governance.md`, `grill.md`, and `grill/SKILL.md`, moved release notes to `docs/guides/release-notes.md`, moved bootstrap scripts into stable `graph.bootstrap`, and removed obsolete `capsule` / `#drawer-root` leftovers and superseded `ADR-005` / `SRC-022` active entries.

- **2026.11.9**
  - Graduated `.agents/skills/deep-research/SKILL.md` into the core portable skills synced when self-contained or requested, and aligned `docs/guides/research-and-access.md` alongside it.
  - Added four reusable source-discovery practices inside `deep-research` and `research-and-access.md`: **Reuse Before Rediscover**, **Four-Line Discovery** (formal authorities, living practitioner communities and podcast show notes, reverse-looking up public `SKILL.md` repositories without executing unaudited scripts, and colloquial/native-language friction terms), **Two-Weight Source Triage & Official-API Access Fallbacks**, and **Mental-Model Delivery + Tiered Source Persistence**.
  - Compare your `AGENTS.md` against the printed starter template to add the `deep-research` trigger row when applicable.

- **2026.11.8**
  - Added outward-looking **prior-art, differentiation, and leverage** checks across top-level governance (`AGENTS.md`, `templates/AGENTS*.md`, `docs/contracts/collaboration-and-governance.md`), architecture positioning (`docs/contracts/architecture-and-modularity.md`, `templates/ARCHITECTURE*.md`), and holistic `/grill` reviews (`docs/guides/grill.md`, `.agents/skills/grill/SKILL.md`).
  - Added the portable, self-contained `.agents/skills/problem-framing/SKILL.md` skill and pre-code requirement-translation rules: turn broad, vague, or negative requests into clear **goal, boundary, constraints, direction, and a phased plan** before building; handle unclear or negative feedback through bounded experience-guided exploration with explicit generalizing summaries; separate sequencing from real conflicts.
  - Revised `.agents/skills/information-architecture/SKILL.md` to lead with outside prior art and leverage, comprehension first, one shared model across views, and material depth before layout polish.

- **2026.11.7**
  - Added `.agents/skills/information-architecture/SKILL.md` for structuring complex knowledge networks, multi-angle data explorations, and large information systems.
  - Updated `docs/contracts/information-organization.md` (pure reader naming, real scale in summary layers, local additions with global verification) and `docs/contracts/frontend-and-visual-discipline.md` (orthogonal visual channels and discrete semantic zoom).

- **2026.11.6**
  - Codified the complete neutral frontend best-practice baseline explicitly across `docs/contracts/frontend-and-visual-discipline.md`, `frontend-design-engineering`, and `grill` (external preference profile + project deviations in `DESIGN.md`, real-world benchmarks + atomic token calibration, 60-30-10 area-intensity harmony and `OKLab`/`OKLCH` interpolation, posture density and `W3C clreq`, finite-state modeling and native primitives, zero hover shift, high-density observability, deep-reading sidenote ergonomics, and bare-URL live browser verification).

- **2026.11.5**
  - Separated **owner product/visual direction** (escalated only on genuine trade-offs with rendered previews/screenshots), **agent specialist UX craft** (`docs/design/DESIGN.md` + lightweight `surface-spec`), and **mandatory frontend engineering baselines** (WCAG 2.2 AA, URL-synced state, race-safe async/form safeguards, accessible primitives, `dvh` / `@container` sizing, and live screenshot visual inspection). Removed the template owner's personal `calm-platter` tokens as a global default and added `.agents/skills/frontend-design-engineering/SKILL.md`.

- **2026.11.4**
  - Added goal-anchored subtraction, promise-implies-non-promise, and 4-layer complexity bounds; kept default rules positive-first; added four universal principles across information organization, source discovery, and open-domain data provenance; made `plain_language_jargon` and `disclaimer_phrases` non-blocking reminders and gave `project_language_mismatch` its own `[severity]` key; added unified POSIX path globs and `[layout].doc_roots`; added Health Constraints to starter `ARCHITECTURE` templates.

- **2026.11.3**
  - Judgments state expectations; observed violations are recorded under the judgment and resolved via one of three resolutions (revise expectation, correct phenomenon, or accept with stronger description).
  - Line budgets, banned folder names, and hedge phrases only remind and never fail the build; `prototype` stage defers ownership, import, role-header, and budget checks to reminders; scripts support older Python with `tomli`.

- **2026.11.2**
  - One owner per fact: point to `docs-policy.toml` instead of repeating `discipline_version` or budgets; `check_docs.py` fails on `hardcoded_version` and `duplicate_module_source`; shortened `AGENTS.md` trigger rows; put cross-module quotes only on ADRs with `affects`; added baseline UI keyboard/contrast/reduced-motion checks.

- **2026.11.1**
  - Added `docs/contracts/information-organization.md`, layered frontend rules, and expectation-first coverage/currency reviews backed by dated sources retrieved at review time.
