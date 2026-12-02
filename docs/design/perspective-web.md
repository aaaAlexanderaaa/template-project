---
id: ui.perspective-web
domain: perspective-ui
kind: surface-spec
stage: usable
summary: "4-view local Project Overview web workbench with newcomer-first orientation, wide-screen master-detail inspection, inline proportional bars, Tufte document reader, and URL-synced state."
promise: "Any reader navigates whole-repo purpose, runtime flow, module boundaries, full documentation with sidenotes, and verbatim lineage across 320px to 3440px viewports and 200% zoom with URL-synced state and zero lost context."
owns:
  - "scripts/projectlib/web/**"
depends_on:
  - perspective.context-pack
sources:
  - SRC-016
---

# Project Overview Web Workbench

## 1. Approval Gate & Design System Link

- **Design status**: `approved` — 4-view workbench direction initially built under `ADR-005` (superseded by `ADR-010`, comparing earlier [frontend-design-options.html](frontend-design-options.html) **Option A:** 4-view topbar workbench, **Option B:** linear narrative scroll, and **Option C:** 3-column IDE browser); Phase 2 specialist UX & frontend engineering refinements implemented directly under `ADR-010` / `SRC-040` (`T-212` in `docs/work.toml`) and verified via live browser screenshots.
- **Project design system**: Follows [docs/design/DESIGN.md](DESIGN.md) for semantic tokens, typographic hierarchy, master-detail responsiveness, proportional visuals, and accessibility baselines.

## 2. Reader, Continuous Action Flow & Spatial Layout

- **Target readers & opening 30-second questions**:
  1. **Unfamiliar visitors**: What does this repository build, what sits outside its scope, how does its runtime/review loop execute, and what does each subsystem/folder own?
  2. **Project owners & reviewers**: Are any decisions `blocked` or is a `/grill` review overdue? Which modules approach size budgets or lag behind commits, and how do `SRC-*` quotes trace through `ADR-*` to code and tasks?
- **Four views & continuous action ergonomics**:
  1. **`Overview` (`导览`)**: Opens with `h1` project title, one-liner, and system `Mermaid` diagram first; renders compact top banners only when `blocked` items or `grill_suggested` review lag exist; places routine `ready_for_check` sign-offs in a collapsible disclosure and lists subsystem code + doc volume, starter reads, and expandable directory responsibilities.
  2. **`Boundaries` (`架构与边界`)**: Sub-modes `Module Matrix`, `Dependency Map`, and `Check Findings`. At `>= 1024px` (and height `> 560px`), tabular modes pair a compact left scan list (1–2 line module summary) with a persistent `372px` right Context Pack inspector (`ArrowUp`/`ArrowDown` & click step cleanly with `0px` list jump; all columns display at `>= 1181px`); below `1024px` they fall back to scroll-anchored inline expansion.
  3. **`Roadmap` (`推进与溯源`)**: Sub-modes `Roadmap & Tasks` (collapsible domain/milestone tree with crisp `1px` indent guides + optional wrapped multi-row decision timeline SVG), `Lineage & ADRs`, and `Git Diff & Tests` (with inline error retry). `Tasks` and `Diff` share the responsive `372px` master-detail inspector on wide screens, while `Lineage & ADRs` expands its 4-column `960px` provenance diagram across full platter width with scroll anchoring so all four columns remain legible together.
  4. **`Documents` (`全库文档`)**: Centered Markdown prose (`<= 700px`) + `240px` right Tufte sidenote rail at `>= 1024px` (inline disclosure below `1024px`) + left index/search/notes drawer (auto-opened on wide desktop `>= 1280px` when first entering `Documents`, keeping the reading area centered in the remaining space; overlay drawer when narrower).
- **Cross-view context & return navigation**: Drilling across views (`Overview` -> `Documents`, `Documents` sidenote -> `Roadmap` trace, `Trace` -> `Boundaries` module) scrolls the target into view and records return history (`#jump-back-btn` + browser `Back`).

## 3. Data Presentation & Signal Separation

- **Proportional visuals + aligned tables**: Inline proportion bars pair with `tabular-nums` numbers for module file budget utilization (respecting `max_style_lines` vs `max_source_lines`), milestone completion (`done/total`), subsystem code + documentation lines, and Git diff `+added / -deleted` counts; topology and lineage relationships use bounded SVGs (`charts.js`, `diagrams.js`).
- **Provenance & resting signifiers**: Every detail card separates `[Human quote & approval]`, `[AI-maintained spec]`, and `[Measured fact]`. Rows carry explicit resting chevrons (`▸`/`▾` for inspect/expand, `→` for view/doc jumps), buttons/controls carry `>= 3:1` `--control-border` outlines, and full file lists expand cleanly beyond the first 6 items.

## 4. URL State, Async Lifecycle & File Split

- **URL parameters synced to `uiState`**: `view`, `bmode`, `dom`, `issues`, `rmode`, `rstate`, `arch`, `swim`, `base`, `doc`, `sel`, `diag`, `lang`, plus `#section` anchors (`pushState` on view/doc/drill transitions, `replaceState` on filter toggles, `popstate` restore).
- **Complete state matrix & safeguards**: Initial loading & fetch-error retry view on `/api/graph`; `150ms`-delayed topbar refresh bar keeping existing data visible; preserved `<textarea>` drafts on failed `POST`, in-flight button locks, `Cmd/Ctrl + Enter` with `event.isComposing` IME guard, focus-first-invalid on empty blocker submit, and `AbortController` protection on `/api/diff`.
- **Modular file split** (within `docs-policy.toml` line budgets: `<= 300` style lines, `<= 500` source lines):
  - Shell & styles: `index.html`, `styles/{tokens,layout,components,overlays,tables-and-inline,inspector-and-bars,prose-and-svg,accessibility}.css`
  - Scripts: `js/{i18n,url_state,api_client,markdown,diagrams,charts,drawer,roadmap_panels,views,interactions,app}.js`
- **Verification**: Verified against [pre-delivery-ui-self-check](../contracts/frontend-and-visual-discipline.md#pre-delivery-ui-self-check) across `360px`, `540px`, `800px`, `1024px`, `1280px`, `2560px`, and `200%` zoom in headless Chromium (`test_chrome_geometry.py`), `test_web_workbench.py`, and `check_docs.py --strict`.
