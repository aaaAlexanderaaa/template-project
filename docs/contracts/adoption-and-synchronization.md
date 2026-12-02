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
   oversized files, and any prior `discipline_version`.
2. **Read core contracts + fact-triggered rules before judging fit**: Open
   `AGENTS.md`, `docs/README.md`, and the contracts under `docs/contracts/`
   (especially any domain triggered by concrete files in the target repo, such
   as styles/UI or multi-subsystem boundaries) before deciding what applies.
3. **Evaluate by concrete repository facts**: Classify each practice as:
   - *Applies & already covered locally* (cite existing local file/mechanism);
   - *Applies & needs adoption* (adapt to the target's stack and `stage`); or
   - *Not applicable* (cite the concrete repository fact, e.g. headless CLI
     with zero HTML/CSS surfaces).
4. **Write settled judgments to disk**: Learning is incomplete if left only in
   chat. Persist agreed rule updates into the target's `AGENTS.md` / `docs/`
   (or ask for confirmation first before copying governance scripts, enabling
   strict CI gates, or modifying product code). Keep private personal-memory
   paths out of public repository commits.
<!-- /required-reading: read-before-judgment -->

<!-- required-reading: existing-directory-safety -->
## 2. Safe Onboarding for New vs Existing 100k+-Line Repositories

- **Empty directory**: State clearly what the new project is, copy or generate
  minimal starter files (`python3 scripts/project.py init`), set
  `identity = "product"` and `default_stage = "prototype"`, and start building.
- **Existing non-empty directory**:
  1. Ensure Git is initialized and existing files are committed before adding
     governance files; if Git cannot be initialized, stop and report to the owner.
  2. Start at `[adoption] stage = "observed"` so `check_docs.py` reports
     unclaimed directories, catch-all buckets, `# Role:` headers, import boundaries,
     and oversized files as non-blocking advisories without breaking existing CI.
  3. Run `read_rules.py onboard --target <repo>` to measure the repository as it
     is today (lines of code, oversized files, catch-all directories, Git state) and `project.py status`
     for project summary; complete a one-time AI-assisted spec baseline
     (confirmed by the owner) to populate `ARCHITECTURE.md` and
     `docs/specs/<domain>/*.md`, recording `SRC-*` verbatim quotes going forward.
  4. When initialized with `--lang zh`, project-authored entrypoints and
     templates (`AGENTS.md`, `ARCHITECTURE.md`, `docs/README.md`, starter
     templates under `templates/`, `docs/specs/`, `docs/sources.toml`,
     `docs/work.toml`), directory overview labels, and CLI output use plain
     Chinese, while shared normative contracts under `docs/contracts/` and
     playbooks under `docs/guides/` remain canonical English single-source
     references unless locally adapted.
<!-- /required-reading: existing-directory-safety -->

<!-- required-reading: incremental-version-sync -->
## 3. Incremental `discipline_version` Upgrades

Each release of `template-project` declares `discipline_version` in
`docs-policy.toml`; no other file repeats the number. To upgrade an
already-adopted repository:

1. Run `python3 <template>/scripts/read_rules.py onboard --target <repo>` to
   compare the target's `discipline_version` with the template's.
2. Run `python3 <template>/scripts/project.py init --target <repo> --sync`.
   This is the only definition of what the command does:
   - **Replaced with the template's copy**: `scripts/check_docs.py`,
     `scripts/project.py`, `scripts/read_rules.py`, `scripts/rule_reading.py`,
     all of `scripts/projectlib/`, `docs/contracts/*.md`, `docs/guides/*.md`,
     `.agents/skills/grill/`, `.agents/skills/onboard-discipline/`,
     `.agents/skills/problem-framing/`, `.agents/skills/deep-research/`,
     `.agents/skills/frontend-design-engineering/`, and
     `.agents/skills/information-architecture/`, plus the starter files
     under `templates/`.
   - **Changed in `docs-policy.toml`**: only `discipline_version` (set to the
     template's), `identity = "template"` switched to `"product"`, and missing
     tool directories added to `harness_paths`. Stage, budgets, collaboration
     mode, and every other setting stay as they are.
   - **Never touched**: `AGENTS.md`, `README.md`, `ARCHITECTURE.md`,
     `docs/README.md`, `docs/specs/**`, `docs/design/**`, `docs/decisions/**`,
     `docs/sources.toml`, `docs/work.toml`, and `architecture-rules.toml`.
   - **Printed**: the full paths of the template's `AGENTS.md` (or
     `AGENTS.zh.md`) and `docs-readme.md` (or `docs-readme.zh.md`) to compare
     with the project's own, any obsolete `startup_disclaimers` severity key
     still in `docs-policy.toml`, and every Markdown line that still hardcodes
     `discipline_version` (outside `docs/decisions/` and archives, including
     configured `[layout].doc_roots`).
3. Merge new or rewritten trigger rows from the printed template file into the
   project's `AGENTS.md`, and replace any hardcoded version with a pointer to
   `docs-policy.toml` (`check_docs.py` reports remaining copies as errors).
4. Read the release notes in Section 4 for every version newer than the one
   you upgraded from, and apply the ones that fit the project.
<!-- /required-reading: incremental-version-sync -->

## 4. Release Notes for Upgrading Projects

Newest first. Each entry lists only what an upgrading project should check.

- **2026.11.9**
  - Graduated `.agents/skills/deep-research/SKILL.md` into the core portable
    skills synced automatically by `project.py init` and `--sync`, and aligned
    `docs/guides/research-and-access.md` alongside it so every downstream
    project is self-contained for domain investigation and source discovery.
  - Added four reusable source-discovery practices inside `deep-research` and
    `research-and-access.md`: **Reuse Before Rediscover** (check existing
    project ledgers, any shared workspace source catalog, and mature external
    compilations before fresh searches), **Four-Line Discovery** (formal
    authorities, living practitioner communities and podcast show notes,
    reverse-looking up public `SKILL.md` repositories without executing
    unaudited scripts, and colloquial/native-language friction terms plus three
    cross-domain entry angles), **Two-Weight Source Triage & Official-API
    Access Fallbacks** (separate discovery weight from settlement weight, handle
    mixed/derived wrappers by layer, switch to official public REST APIs or
    `/llms.txt` on JS shells or `403`s without bypassing auth/paywall/bot
    controls), and **Mental-Model Delivery + Tiered Source Persistence**
    (project-local vertical sources stay in the project's ledger; durable
    cross-project hubs promote back to a shared catalog when present).
  - Compare your `AGENTS.md` against the printed starter template to add the
    `deep-research` trigger row.

- **2026.11.8**
  - Added outward-looking **prior-art, differentiation, and leverage** checks
    across top-level governance (`AGENTS.md`, `templates/AGENTS*.md`,
    `docs/contracts/collaboration-and-governance.md`), architecture positioning
    (`docs/contracts/architecture-and-modularity.md`,
    `templates/ARCHITECTURE*.md`), and holistic `/grill` reviews
    (`docs/guides/grill.md`, `.agents/skills/grill/SKILL.md`): check whether an
    existing product already solves the need (saving 100% of build cost when it
    does), survey strong open-source/commercial/mainstream/niche products before
    locking a new domain or major feature, reuse external tools/public
    datasets/authorities instead of hand-maintaining weaker copies, and avoid
    obvious weak spots in supporting areas.
  - Added the portable, self-contained `.agents/skills/problem-framing/SKILL.md`
    skill (synced by `init` / `--sync`) and pre-code requirement-translation
    rules in `AGENTS.md` / `collaboration-and-governance.md`: turn broad, vague,
    or negative requests into clear **goal, boundary, constraints, direction,
    and a phased plan** before building; handle unclear or negative feedback
    through bounded experience-guided coarse-to-fine exploration with explicit
    generalizing summaries rather than random one-off tweaks; and separate
    sequencing from real UX/architecture conflicts when the owner wants
    everything.
  - Revised `.agents/skills/information-architecture/SKILL.md` to lead with the
    same self-contained outside prior-art and leverage gate (protecting blank
    standalone repos too), put **comprehension first** (plain annotated essays
    beat flowcharts for explanations; synced public data beats sparse manual
    tables; exploded views only where spatial structure genuinely wins), require
    **one shared model across all views** (no unrelated standalone charts), and
    verify material depth before layout polish.
  - Compare your `AGENTS.md` and `ARCHITECTURE.md` Section 1 against the
    printed starter templates to merge the updated pre-code perspective wording
    and differentiation/leverage slots.

- **2026.11.7**
  - Added the portable, self-contained
    `.agents/skills/information-architecture/SKILL.md` skill (synced by
    `init` / `--sync`) for structuring complex knowledge networks, multi-angle
    data explorations, and large information systems. It defines five observable
    target-state reader capabilities ("exploded view" clarity without mandating
    one fixed layout), a three-band balance corridor (too shallow vs. balanced
    target vs. over-engineered), practical visual-channel and discrete
    semantic-zoom rules, 10x local-growth practices, three reference archetypes,
    and six pre-delivery probes while delegating specialized research, frontend
    engineering, prose editing, and review to their owning skills.
  - Updated `docs/contracts/information-organization.md` (pure reader naming,
    real scale in summary layers with foldable prerequisite steps and external
    authority boundaries, local additions with global verification) and
    `docs/contracts/frontend-and-visual-discipline.md` (orthogonal visual
    channels and discrete semantic zoom). Compare your `AGENTS.md` against the
    printed template to add the `information-architecture` skill trigger in the
    information-organization row.

- **2026.11.6**
  - `docs/contracts/frontend-and-visual-discipline.md` and the
    `frontend-design-engineering` and `grill` skills now codify the complete
    neutral frontend best-practice baseline explicitly so agents apply it
    reliably: read an external owner preference profile and keep only project
    deviations in `docs/design/DESIGN.md`; align visual direction through
    real-world cross-domain benchmarks plus atomic official-token calibration
    and live interactive validation rather than fake full-page mockups; pair
    official color scales with whole-screen 60–30–10 area-intensity harmony,
    `OKLab`/`OKLCH` interpolation, off-white optical elevation, and honest
    translucency legibility bounds; scale density by application posture and
    follow `W3C clreq` CJK-Latin typography; enforce explicit finite-state
    modeling, DOM/SVG/Canvas rendering boundaries, native Web Platform
    primitives, INP task yielding, feedback-first interruptible interaction
    physics, zero dead areas, `0px` hover shift (`pointer-events: none` floating
    tooltips), high-density calm observability (Tufte Micro/Macro + Shneiderman
    Overview/Zoom-Filter/Details-on-Demand with live denominators, Focus+Context,
    and proportional visual space budgets, never faking minimalism by deleting
    data), deep-reading ergonomics (unified reading sheet, non-blocking left TOC,
    aligned collision-free sidenotes, pointer-leave auto-dismissing inline
    transclusion without `×` hunting, and half-screen/mobile inline pop-in
    fallback beneath the paragraph), and bare-URL full-page live scroll +
    interactive browser verification (never a static `y=0` screenshot alone).
  - If your `docs/design/DESIGN.md` copies the owner's general taste, move that
    content to the owner's own profile and keep only project deviations, using
    the updated deviation, posture, harmony, and physics slots in
    `templates/design-system.md`.

- **2026.11.5**
  - `docs/contracts/frontend-and-visual-discipline.md` and
    `docs/contracts/collaboration-and-governance.md` now separate **owner
    product/visual direction** (escalated only on genuine trade-offs with
    rendered visual previews/screenshots and plain outcome language—never fake
    multiple-choice quizzes on specialist details), **agent specialist UX craft**
    (`docs/design/DESIGN.md` + lightweight `surface-spec` files), and
    **mandatory frontend engineering baselines** (WCAG 2.2 AA, URL-synced state,
    race-safe async/form safeguards, accessible primitives, `dvh` / `@container`
    sizing, and live screenshot visual inspection). The template owner's personal
    `calm-platter` tokens are no longer shipped as a global default.
  - Compare your `AGENTS.md` and `docs/README.md` with the printed starter
    files to drop outdated `calm-platter` default wording and add
    `docs/design/DESIGN.md` (`templates/design-system.md`) when your project
    has a UI. The portable UI derivation and audit workflow is synced to
    `.agents/skills/frontend-design-engineering/SKILL.md`.
- **2026.11.4**
  - Goal-anchored subtraction, promise-implies-non-promise, and 4-layer
    complexity bounds are now explicit (`AGENTS.md`, `ARCHITECTURE.md`,
    `architecture-and-modularity.md`, `collaboration-and-governance.md`):
    subtraction rethinks how to meet the goal rather than abandoning it, owner
    choices keep the main goal separate from opportunistic side fixes, each
    module stays centered on its primary promise, and `scripts/` stays capped at
    universal structural checks rather than framework-specific parsers.
  - Compare your `docs/README.md` against the printed template `docs-readme`
    file: default-loaded rules state positive outcomes and clear boundaries
    rather than piling up negative examples (`docs/README.md#language-standard`).
  - Added four concise universal principles: separating stable structure from
    volatile catalogs and keeping maintenance out of reader navigation
    (`information-organization.md`), discovering strong sources through
    practitioners and checking counter-arguments (`docs/guides/research-and-access.md`), and
    separating exact engineering facts from multi-definition open-domain data
    without fabricated precision (`delivery-and-verification.md`).
  - `plain_language_jargon` is now a non-blocking reminder alongside
    `disclaimer_phrases` (which also replaces rule ID `startup_disclaimer`),
    and `project_language_mismatch` uses its own `[severity]` key; remove any
    obsolete `startup_disclaimers` entry from `docs-policy.toml`.
  - `check_docs.py` and `project.py status` now use unified POSIX path globs
    (`*` within a segment, `**` across directories, `[...]`) and support
    optional repository-bounded `[layout].doc_roots` folders or files (such as
    `["hosts", "runbooks"]`).
  - Starter `ARCHITECTURE` templates now include a Health Constraints section,
    and holistic `/grill` checks start with open expectation violations and
    subtraction candidates (see "Judgments, Expectations & Three Resolutions" in
    `collaboration-and-governance.md`).
- **2026.11.3**
  - When a decision is recorded, also write its expectation: what should
    happen, and what would show it is wrong. When later work contradicts it,
    record the violation and its resolution under that decision (see "Judgments,
    Expectations & Three Resolutions" in `collaboration-and-governance.md`).
  - Line budgets, banned folder names, and hedge phrases now only remind; they
    no longer fail the build, even with `--strict`. Hedge phrases are checked
    only in `AGENTS.md`, `docs/README.md`, contracts, guides, and templates.
  - A `prototype` project or module no longer fails on ownership, imports,
    role headers, or budgets; these become reminders until the stage changes.
  - The scripts run on older Python when `tomli` is installed; Python 3.11+
    needs nothing extra.
- **2026.11.2**
  - Keep each fact in one file: point to `docs-policy.toml` instead of
    repeating `discipline_version` or line budgets, point to `docs/work.toml`
    instead of repeating task states, and drop hard-coded counts such as "six
    contracts".
  - `check_docs.py` now fails on two new errors until they are fixed:
    `hardcoded_version` (a Markdown line that copies `discipline_version`) and
    `duplicate_module_source` (a module spec that re-lists a quote an ADR
    already brings through `affects`). Expect the first run after `--sync` to
    fail; remove the copies it lists.
  - Rewrite each trigger row in `AGENTS.md` as one or two sentences: when it
    applies, which contract section to read first (`read_rules.py prepare
    --concern <topic>`), and the one rule that must never be missed. Keep
    numbers and step lists in the contracts only.
  - Put a quote in a module spec's `sources` only when it is about that
    module. Record a quote behind a cross-module decision once in the ADR's
    `sources` with `affects`; `project.py context` shows it on each affected
    module as a one-line reference.
  - If the project has a web UI: give inputs and other controls a border color
    with at least 3:1 contrast, show a visible `:focus-visible` outline, make
    expandable rows usable with Enter/Space, let Esc close menus and drawers and
    return focus to the button that opened them, and honor
    `prefers-reduced-motion`.
- **2026.11.1**
  - Organize reader-facing docs, screens, and knowledge content with
    `docs/contracts/information-organization.md`.
  - Confirm the frontend meets the mandatory best-practice baseline (measured
    contrast, keyboard, focus, states), and record any owner preferences that
    should replace the default calm-platter style in `docs/design/`.
  - Run coverage or currency reviews with expectation-first lists and dated
    sources retrieved at review time.
