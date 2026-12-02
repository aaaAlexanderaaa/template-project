---
doc_type: design-system
status: current
authority: normative
---

# `template-project` — Local Web Overview Design System (`DESIGN.md`)

This file owns the visual direction, spatial interaction model, device ergonomics, and semantic tokens for `template-project`'s local Project Overview workbench (`scripts/projectlib/web/`), grounded in owner direction `SRC-038` and `SRC-040` (`ADR-010`, superseding `ADR-005`). Downstream repositories adopting `template-project` establish their own `docs/design/DESIGN.md` from `templates/design-system.md` rather than inheriting this product-specific system as a global rule.

## 1. Approval Status, Audience & Device Context

- **Approval status & sources**: `approved` — overall 4-view desktop workbench direction initially built under `ADR-005` (now superseded) and made domain-neutral with specialist UX & frontend engineering refinements (master-detail inspection, newcomer-first overview hierarchy, inline proportional encodings, URL-synced state, and WCAG/viewport/screenshot verification) applied directly by the agent under `ADR-010`, `SRC-038`, and `SRC-040` (subject to owner visual review of rendered screenshots).
- **Primary users & usage cadence**:
  1. **Unfamiliar visitors** opening the repository overview to grasp within 30 seconds what the system does, how its runtime/governance loop works, and how domains and folders divide responsibility.
  2. **Project owners & reviewers** scanning module health, stepping through tasks and verbatim lineage (`SRC-*` -> `ADR-*` -> modules -> tasks), reading full specs with contextual notes, and approving or resolving blockers.
- **Target devices & environment**: Desktop pointer+keyboard primary (`540px–3440px` splits and ultrawide monitors), remaining fully operable down to `320–360px` mobile/touch viewports and `200%` browser zoom (`@media (pointer: coarse)` hit areas and `safe-area-inset` respected).

## 2. Core Domain Objects & Dominant Interaction Model

- **Core objects & relationships**: Domains -> Modules (`owns`, `depends_on`, line budgets, violations, git lag), Milestones -> Tasks (`blocked`, `ready_for_check`, `active`, `done`), Verbatim Sources (`SRC-*`) <-> Decisions (`ADR-*`), and Repository Documents.
- **Chosen spatial & interaction model (`ADR-010`)**:
  - **Overview (`导览`)**: Natural page scroll (`max-width: 1080px`). Opens immediately with a clear `h1` repository title, one-liner, and end-to-end runtime `Mermaid` flow; surfaces compact top alert banners *only* for active `blocked` decisions or review-accumulation nudges (`grill_suggested`), placing routine `ready_for_check` sign-offs inside a collapsible summary/section after core architecture so newcomers never land on a wall of admin rows.
  - **Boundaries (`架构与边界`) & Roadmap (`推进与溯源`)**: On wide viewports (`>= 1024px` and height `> 560px`), card-detail tabular modes (`matrix`, `findings`, `tasks`, `diff`) use a **split master-detail workspace** (`minmax(0, 1fr) 372px` inside a `1200px` container) with compact 1–2 line scan rows on the left and full Context Pack details on the right, updating with `0px` vertical list jump via click or `ArrowUp`/`ArrowDown` (at `>= 1181px`, all Priority+ table columns stay visible; `1024–1180px` hides only `.col-pri-3`). Wide multi-column diagrams (`map`, and `trace`'s 4-column `960px` lineage flow) span the full platter width, timeline views wrap into readable 4-card rows (`~750px`), and narrower viewports (`< 1024px`) or `200%` zoom collapse cleanly to inline expansion with scroll anchoring.
  - **Documents (`全库文档`)**: Natural page scroll with a sticky document path bar, centered prose (`<= 700px`), right-margin Tufte sidenotes anchored cleanly within document height on wide screens (inline disclosure when narrow), and a document index drawer that defaults open on wide desktop (`>= 1280px`) while centering the reading area inside the remaining viewport width.
  - **Cross-view return path**: Any cross-view drill-down (`Overview` -> `Documents`, sidenote -> `Roadmap` trace, `Trace` -> `Boundaries` module) records navigation history so both browser `Back` and the floating `Back to ...` pill return the reader to their exact prior view and scroll position.
- **URL state & navigation contract**: View (`view`), sub-modes (`bmode`, `rmode`), filters (`dom`, `issues`, `rstate`, `arch`, `swim`, `base`), selected document (`doc` + `#fragment`), active inspected item (`sel`), and UI language (`lang`) sync to the URL (`history.pushState` on navigation, `replaceState` on typing/filtering, `popstate` listener) so refresh, shared links, and Back/Forward work identically in live `serve` and exported HTML modes.

## 3. Visual Direction, Typography & Semantic Tokens

- **Visual character & rationale**: Restrained, neutral light-gray canvas (`#F5F5F7`) with crisp white working surfaces (`#FFFFFF`), translucent blur overlays, and `>= 3:1` control/chart borders—keeping attention on architecture diagrams, proportional telemetry bars, and verbatim text without decorative noise.
- **Typographic scale & hierarchy**:
  - System sans-serif + CJK stack (`--font-sans`), serif display option for document `h1` (`--font-serif`), monospace for identifiers/code (`--font-mono`), `tabular-nums` on all counters and numeric columns.
  - Deliberate hierarchy steps: hero/doc `h1` `22–23px` (`600`), section `h2` `16.5px` (`600`), body `14px` (`400`, line-height `1.55–1.72`), table/control `13px`, secondary metadata `12px`.
- **Semantic color & surface tokens** (`scripts/projectlib/web/styles/tokens.css`, all active text pairs `>= 4.5:1` and interactive/graphical borders `>= 3:1`):
  - Surfaces: `--bg-canvas: #F5F5F7`, `--bg-platter: #FFFFFF`, `--bg-subtle-hover: rgba(0, 0, 0, 0.035)`, `--bg-vibrancy: rgba(255, 255, 255, 0.82)`
  - Ink roles: `--ink-primary: #1D1D1F` (`15.5:1`), `--ink-secondary: #51555E` (`6.9:1`), `--ink-tertiary: #6B7079` (`4.57:1` on canvas, `4.98:1` on platter; tinted SVG boxes and wash rows promote secondary text to `--ink-secondary` so contrast stays `>= 5.8:1`)
  - Borders & focus: `--hairline: rgba(0, 0, 0, 0.075)` (decorative row dividers only), `--control-border: #868B96` (`>= 3.14:1` on canvas and platter—used on inputs, quiet buttons, radio items, and SVG node strokes), `:focus-visible` `2px solid var(--accent-primary)`
  - Semantic signals: `--accent-primary: #2F5D8A`, `--status-ok: #3B7A57`, `--status-warn: #B87333`, `--status-err: #B84040`—always paired with text labels or distinct shapes.
- **Sizing & viewport resilience**: Content-sized topbar tabs (zero hardcoded pixel tab widths, hidden bold pseudo-element prevents active shift), `>= 24px` desktop interactive targets (`>= 40px` under `pointer: coarse`), and adaptive vertical scrolling when viewport height is short (`max-height: 560px`, such as `200%` zoom) so filter bars never crush table height.

## 4. Component Primitives, Data Visuals & Signifiers

- **Interactive signifiers & focus discipline**: Selectable/expandable rows display explicit resting chevrons (`▸`/`▾` or `→` for cross-view jumps); `.md-prose a` uses underlined `--accent-primary`; overlays (`#doc-drawer`, `#more-menu`) move focus inside on open, close on `Escape` or outside click, and restore focus to their trigger; sticky headers pair with `scroll-margin-top` so keyboard focus is never hidden.
- **Proportional data encodings (`ADR-010`)**: Inline proportion bars accompany exact `tabular-nums` figures for module max-file budget utilization (using `max_style_lines` for stylesheets and `max_source_lines` for code), milestone task completion (`done / total`), subsystem code + documentation volume, and Git diff `+added / -deleted` deltas.
- **Motion & async safeguards**: Instant row/tab selection, `150ms` delayed topbar progress indicator, preserved form drafts across failed mutations, in-flight button locks, `AbortController` race protection on diff fetches, and full `@media (prefers-reduced-motion: reduce)` support.
