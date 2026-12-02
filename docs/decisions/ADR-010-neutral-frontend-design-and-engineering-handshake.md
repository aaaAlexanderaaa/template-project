---
id: ADR-010
kind: decision
status: current
title: "Make the frontend discipline domain-neutral, couple frontend design (`DESIGN.md`) with frontend engineering baselines, and package an on-demand skill"
sources:
  - SRC-038
  - SRC-040
  - SRC-041
  - SRC-042
  - SRC-043
  - SRC-044
affects:
  - discipline.entry-and-contracts
  - discipline.guides-and-skills
  - discipline.templates
  - perspective.server
  - ui.perspective-web
  - exemplar.shared
supersedes:
  - ADR-005
---

# ADR-010: Domain-Neutral Frontend Design & Engineering Handshake (`DESIGN.md` + Engineering Baseline + Skill)

- **Context & problem**:
  1. **Personal preferences shipped as template defaults froze design thinking (`SRC-038`).**
     Even after `ADR-006` placed principles and WCAG baselines above owner
     preferences, keeping concrete `Calm-Platter` tokens (`#F5F5F7`, `32px`
     topbar, `28px` statusbar, single white platter) and a 4-choice page shell
     inside `frontend-and-visual-discipline.md` and `templates/surface-spec*.md`
     turned one owner's desktop preference into a rigid template. Agents copied
     those ready-made parameters rather than deriving spatial structure,
     typographic contrast, or data encodings from the product's actual tasks.
  2. **Frontend design and frontend engineering were conflated, leaving gaps in both (`SRC-038`).**
     An owner without a frontend background can supply personal preferences and
     dislikes, not professional UI/UX or frontend engineering best practices.
     The contract lacked both a structured design derivation path (from domain
     objects, continuous action cadence, and target pointer/touch devices to
     layout and visual hierarchy) and dynamic frontend engineering safeguards
     (URL-synced state, race-safe async lifecycles, accessible headless
     primitives, form usability, content-out sizing, and `dvh` viewport safety).

- **Chosen approach**:
  1. **Keep `template-project` neutral and decouple personal taste (`SRC-038`)**:
     - Remove Section 4 (`Owner Preferences: Default Calm-Platter Style`) from
       `docs/contracts/frontend-and-visual-discipline.md` and remove default
       `calm-platter` prompts from `templates/AGENTS*.md`,
       `templates/surface-spec*.md`, `README*.md`, and `rule_reading.py` (while
       retaining `SRC-022` as the local design history of `perspective-web` in
       `docs/design/perspective-web.md`).
  2. **Explicitly separate yet couple Frontend Design and Frontend Engineering**:
     - Restructure [frontend-and-visual-discipline.md](../contracts/frontend-and-visual-discipline.md)
       around two linked disciplines bridged by `docs/design/DESIGN.md` and
       per-view `surface-spec` files:
       * **Frontend Design** (context-dependent; executive direction vs. specialist craft):
         owner approval gates overall product/visual direction and genuine workflow
         trade-offs (presented visually with rendered previews/screenshots and
         plain outcome trade-offs), while specialist UX craft—deriving spatial
         models from continuous actions, establishing typographic contrast and
         resting signifiers, and choosing proportional visuals vs. aligned
         tables—is executed directly by the agent rather than turned into
         text-only multiple-choice quizzes (`SRC-040`).
       * **Frontend Engineering** (style-independent, mandatory baseline):
         WCAG 2.2 AA + desktop/touch target ergonomics, URL-synced view state,
         complete async state matrices with concurrency/submit guards, native
         semantics + mature headless primitives, form safeguards, content-out
         sizing with `dvh` / `@container`, and restrained compositor motion.
     - Align [architecture-and-modularity.md](../contracts/architecture-and-modularity.md#css-modularity)
       with semantic tokens and shared interaction primitives.
  3. **Add `templates/design-system*.md` (`DESIGN.md`) and slim `templates/surface-spec*.md`**:
     - Ship bilingual `templates/design-system.md` / `design-system.zh.md` via
       `project.py init` (`doc_type: design-system`, requiring zero new parser
       branches in `loader.py`) so adopting UI projects establish a project-wide
       visual and interaction handshake in `docs/design/DESIGN.md`.
     - Slim `templates/surface-spec*.md` to per-screen approval, continuous
       action flow, data encoding rationale, URL parameters, and state checks.
  4. **Package portable `.agents/skills/frontend-design-engineering/SKILL.md` (transferred via `init` / `--sync`)**:
     - Provide a self-contained, zero-internal-reference on-demand skill covering
       Phase A (design derivation, per-view spec handoff, & visual diagnostics),
       Phase B (engineering execution), shortcut rebuttals, and live browser
       audit steps, while wiring `docs/design/DESIGN.md` into `context_pack.py`
       task design docs and `validator.py` source reference checks.
  5. Record the expectation violations under `ADR-005` and `ADR-006`, and bump
     `discipline_version` in `docs-policy.toml` to `2026.11.5`.

- **Trade-offs & rejected alternatives**:
  - Keeping `Calm-Platter` inside the template as an optional bundled preset was
    rejected by the owner (`SRC-038`): moving personal preferences and dislikes
    to the owner's personal memory keeps `template-project` cleanly neutral for
    all adopters and prevents agents from defaulting to one admin-table look.
  - Putting the full design workflow and anti-shortcut playbooks inside default
    contracts was rejected (`ADR-009`): non-UI repos pay zero context cost when
    step-by-step procedures live in an on-demand skill.
  - Dropping per-view `surface-spec` files completely was rejected (`SRC-038`):
    `DESIGN.md` owns project-wide tokens and interaction models, while a
    lightweight `surface-spec` keeps per-screen `owns` globs, URL parameters,
    and async states traceable in `ProjectGraph`.

- **Expectation**:
  1. Adopting projects with UIs derive a project-specific `docs/design/DESIGN.md`
     from application posture, domain objects, continuous user actions, target
     devices, and owner inputs (the owner's personal preference profile kept
     outside the repository, plus recorded project deviations) rather than
     inheriting `template-project`'s `Calm-Platter` palette or 4-archetype
     shell. Visual direction alignment starts from real-world cross-domain
     benchmarks and atomic official-token / interactive harmony calibration
     rather than AI-invented fake mockups, and colors combine official scales
     with whole-screen area-intensity and `OKLab`/`OKLCH` harmony.
  2. Built or audited frontends satisfy both design clarity (clear focal
     hierarchy, stable continuous actions, relationship-matched visuals,
     visible signifiers, `clreq` typography, honest materiality, panel weight
     proportional to content) and engineering baselines (URL-synced state,
     explicit finite states, native Web Platform & accessible headless
     primitives, rendering-layer fit, INP & feedback-first physics, multi-device
     resilience, and live scrolling + interactive browser screenshot audits).
  *Wrong if* downstream projects still converge onto an unconsidered template
  layout, rely on static `y=0` screenshots that miss broken scrolling, skip
  URL/state-model/primitive/harmony engineering checks, push specialist
  UX/engineering judgments onto non-frontend owners as text-only fake choices
  without visual previews, derive a project-wide style from AI-generated fake
  comps or hand-mixed palettes, copy the owner's personal profile into the
  repository, or require parser growth in `scripts/` to maintain `DESIGN.md`.

- **Observed violation & resolution (2026-11-27, `SRC-040`)**:
  - *Observed*: Treating all of "Frontend Design" as requiring owner multiple-choice
    selection caused the agent during `T-212` to package three specialist UX/engineering
    fixes (master-detail anti-jump, newcomer-first overview order, proportion bars)
    into text-only technical options without showing a single screenshot of the
    unseen UI, and to record the owner's default clicks as `SRC-039` ("owner approval").
    Capturing real screenshots immediately exposed both that false attribution and
    a 1-character-per-line vertical CJK wrapping defect missed by 37 DOM tests.
  - *Resolution (Accept with stronger description — applied in `ADR-010`, `collaboration-and-governance.md`, `frontend-and-visual-discipline.md`, and `SKILL.md`)*:
    Split UI decisions into (1) genuine product/aesthetic trade-offs owned by the
    human owner and always presented with rendered screenshots/previews and plain
    trade-offs, and (2) specialist UX/interaction craft + engineering baselines
    executed directly by the agent and verified via visual screenshot inspection;
    retire `SRC-039` so ungrounded technical defaults never masquerade as owner mandates.

- **Observed violation & resolution (2026-11-27, `SRC-041`)**:
  - *Observed*: While helping the owner write down his aesthetic preferences,
    the agent showed six rounds of rendered specimens built around one scene
    (an alert dashboard) with palettes it mixed by hand. The owner rejected the
    colors and styling, pointed out a dense left-side visualization next to a
    right-side list holding only a few items, and noted that an earlier style
    distilled from one scene had already failed to generalize. The contract had
    no rule for where owner taste lives, how to show visual options to a
    non-designer, or where colors come from.
  - *Resolution (Accept with stronger description — applied in `frontend-and-visual-discipline.md` Sections 1–2, the `frontend-design-engineering` skill Steps 2–3, `templates/design-system*.md`, and the grill skill and guide)*:
    The owner's personal preference profile stays outside the repository and
    `DESIGN.md` records only project deviations from it; visual direction is
    chosen from multi-scene specimens built on mature design systems with key
    parameters labeled in plain words; colors come from official tokens and
    published data-visualization palettes, and adjacent panels carry visual
    weight proportional to their information. The owner approved these three
    neutral rules; his personal taste stays in his private memory.

- **Observed violation & resolution (2026-11-28, `SRC-042`)**:
  - *Observed*: Attempting to follow `SRC-041`'s "multi-scene specimens" rule
    by generating AI-built fake full-page mockups failed twice: an agent still
    hand-mixed colors, missed broken `sticky` scroll behavior because it only
    inspected a static `y=0` capture, and flattened a future-facing domain into
    isolated color swatches without testing whole-screen color intensity,
    gradients, honest translucency, motion physics, or full frontend posture
    coverage. When the owner reviewed the resulting panoramic research, he
    pointed out that universal best practices an LLM "knows in theory" are
    silently skipped unless explicitly written down and triggered in the
    discipline.
  - *Resolution (Accept with stronger description — applied in `frontend-and-visual-discipline.md`, `.agents/skills/frontend-design-engineering/SKILL.md`, `templates/design-system*.md`, `docs/guides/grill.md`, `.agents/skills/grill/SKILL.md`, and `adoption-and-synchronization.md`)*:
    Replace AI-generated fake full-page specimens with real-world cross-domain
    benchmarks, atomic official-token calibration, and interactive validation;
    explicitly codify all six missing neutral best-practice blocks (holistic
    60–30–10 / `OKLab` harmony & honest materiality, application posture &
    `W3C clreq` typography, feedback-first interruptible interaction physics &
    zero dead areas, explicit finite-state modeling / rendering-layer bounds /
    native Web Platform primitives / INP yielding, and mandatory live scroll +
    interactive browser screenshot audits) while keeping personal taste outside
    the repository.

- **Observed violation & resolution (2026-11-28, `SRC-043`)**:
  - *Observed*: The initial three-scene validation proof achieved calm visual
    harmony by stripping away real information density (a 5-row toy workbench
    and a 1-paragraph reading specimen without deep-reading marginalia or
    mobile note ergonomics). The owner pointed out that true elegance hides
    complexity inside calm simplicity without sacrificing holistic or
    underlying observability, and asked for explicit deep-reading best
    practices (such as Substack, Tufte CSS, and Gwern's sidenote research).
  - *Resolution (Accept with stronger description — applied in `frontend-and-visual-discipline.md`, `.agents/skills/frontend-design-engineering/SKILL.md`, `templates/design-system*.md`, and `adoption-and-synchronization.md`)*:
    Explicitly codify two additional neutral best-practice pillars: (1)
    high-density calm observability (Tufte Micro/Macro Readings + Shneiderman
    Overview/Zoom-Filter/Details-on-Demand, live exact denominators, and
    Focus-plus-Context backdrops—rejecting low-information "empty minimalism"),
    and (2) deep-reading architecture (unified reading sheet, non-blocking
    wide-screen TOC, aligned collision-free bidirectionally highlighted
    sidenotes, zero-jump inline transclusion, and mobile inline pop-in or
    bottom-sheet degradation instead of bottom endnotes).

- **Observed violation & resolution (2026-11-28, `SRC-044`)**:
  - *Observed*: Hands-on testing of the dense observability and deep-reading
    proofs exposed five real execution gaps missed by static screenshots:
    (1) dynamic hover text in a wrapping flow bar shifted the chart down so
    dots slid away from the cursor in an infinite hover loop; (2) an operations
    dashboard inherited a narrative storytelling rail and a redundant
    half-screen host-bar column whose visual space did not match its
    information density; (3) hover glossary previews stayed open until the
    reader hunted for an explicit `×` button; (4) half-screen desktop windows
    (`~760px`) dumped right-margin sidenotes to the bottom of the section
    instead of expanding inline beneath the exact paragraph; and (5) screenshot
    testing passed a `#/deep-proof` hash URL while opening the bare standalone
    HTML file fell back to an unrelated default route.
  - *Resolution (Accept with stronger description — applied in `frontend-and-visual-discipline.md`, `.agents/skills/frontend-design-engineering/SKILL.md`, and `templates/design-system*.md`)*:
    Add explicit universal guards for `0px` hover layout shift (`pointer-events: none`
    floating tooltips and generous mark hit areas), proportional visual space
    budgets matched to information density and operational role, pointer-leave
    auto-dismissing reading previews (no `×` hunt), half-screen (`~760–920px`)
    inline paragraph annotation reflow, and live pre-delivery audits opened on
    the exact bare default URL users actually open.
