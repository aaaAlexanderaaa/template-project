---
doc_type: contract
status: current
authority: normative
---

# Frontend Design, Engineering & Data Presentation Discipline

<!-- required-reading: frontend-layers -->
## 1. Decision Layers, Handshake & Approval Gate

Frontend work separates context-driven **design** from mandatory **engineering** while linking them through `docs/design/DESIGN.md` (`styles/tokens.css` + layout rules) and per-view `docs/design/<surface>.md` (`kind: surface-spec`). For step-by-step derivation, visual benchmark alignment with a non-designer owner, and symptom diagnosis, load `.agents/skills/frontend-design-engineering/SKILL.md`.

| Layer | Role | Who decides | Authoritative artifact |
|---|---|---|---|
| **1. Product & visual direction** | Primary audience, overall visual character, owner preferences/dislikes, and real workflow trade-offs | Human owner, choosing from rendered visual previews & plain trade-offs | `docs/design/DESIGN.md` + `docs/design/<surface>.md` |
| **2. Specialist design craft** (Section 2) | Spatial layout, focal hierarchy, resting signifiers, and data encodings derived from user actions and target devices | Agent executes directly (shown visually for owner review) | `docs/design/` |
| **3. Engineering & ergonomic baseline** (Section 3) | Measurable accessibility, URL state, async/form safeguards, accessible primitives, resilient CSS, and Core Web Vitals | Mandatory in every project | Verified in code and live browser |
| **4. Reference practices** (Section 4) | Proven products, design systems, and HCI research | Informative only | Cited for the mechanism solved |

- **Owner preference profile**: Read an external owner preference profile when provided; `docs/design/DESIGN.md` records only project-specific deviations rather than copying personal taste into the repo.
- **Conflicts resolve upward**: Measurable accessibility, contrast, keyboard, and device baselines always outrank stylistic preferences; adjust failing tokens and state plainly what changed.
- **Visual-first approval gate**: Pause (`blocked` in `docs/work.toml`) only for genuine product or visual direction trade-offs, attaching rendered previews or real screenshots (including current screens when modifying an existing UI) with plain outcome trade-offs. Execute single-answer UX and engineering fixes directly and show screenshots. Inherited UI code or old drafts never count as consent.
- **Visual alignment**: Align visual direction across multiple scenes using real-world benchmarks, official design-system tokens, and live interactive surfaces rather than single-screen fake mockups (step-by-step flow in `frontend-design-engineering/SKILL.md`).
- **Plain UI wording**: Match the repository's chosen language and translate internal enums (`ready_for_check`, `stable`, `blocked`, `approved`) into ordinary words.
<!-- /required-reading: frontend-layers -->

<!-- required-reading: frontend-design-principles -->
## 2. Frontend Design Standards (Space, Hierarchy, Data & Harmony)

1. **Derive layout from application posture and continuous actions**:
   - Name the first-30-second question, application posture (long-session workspace, quick utility, background exception monitor, or embedded host view), and dominant repeated action ([information-organization.md](information-organization.md#reader-task-first)).
   - *Sequential triage*: keep list coordinates stable (persistent side inspector or keyboard preview instead of shifting sibling rows).
   - *Side-by-side comparison*: align compared items in parallel panes or columns.
   - *Deep reading*: use a calm unified reading sheet (comfortable measure: `45–75` Latin / `25–40` CJK chars), one restrained control bar, non-blocking left TOC + progress, and vertically aligned collision-free right sidenotes on wide screens.
   - *Deep-reading inline previews & narrow fallback*: hover/tap definitions open without covering the current line and **auto-dismiss on pointer-leave** (plus outside click and `Escape`, never forcing readers to hunt for a close `×`). On **half-screen desktop (`~760–920px`) and mobile**, notes open **inline directly beneath the paragraph** (or in a bottom sheet)—never dumped at the bottom of the section or document.
   - *System overview*: order for newcomers (`Purpose & Scope -> Runtime Flow & Constraints -> Subsystems -> Active Decisions & Work -> Source Docs`).
   - *Density scaling*: share one token family across `compact`, `regular`, and `spacious` views, keeping shadows on floating overlays rather than data cells.
2. **Hierarchy, typography & resting signifiers**:
   - Establish one clear primary focal point per view with deliberate size, weight, and spacing contrast between conclusions/blockers and secondary metadata.
   - Apply mixed CJK-Latin typesetting (`W3C clreq`), `text-wrap: balance` on Latin headings (avoid it on CJK headings where balancing splits 2–4 character words awkwardly; rely on natural wrapping and measured width instead), `text-wrap: pretty` on prose, and `font-variant-numeric: tabular-nums` on numeric columns.
   - Make clickable rows, editable fields, disclosures, and links look operable at rest without hover guesswork.
3. **Spatial consistency**:
   - Keep recurring navigation and primary controls in stable order and coordinates; disable unavailable actions in place rather than hiding or reshuffling them, and never rely only on hidden shortcuts.
4. **Data presentation & high-density observability**:
   - Encode by perceptual accuracy (position > length > angle/area > color intensity; Cleveland & McGill, 1984) with orthogonal visual channels (one meaning per channel, small channel count per view) and discrete semantic zoom for multi-level hierarchies.
   - **Never fake minimalism by deleting real data**: preserve high information density with low visual noise (Tufte *Micro/Macro Readings* + Shneiderman *Overview First -> Zoom & Filter -> Details on Demand*), keep live exact denominators (`N visible / total`), retain dimmed Focus-plus-Context backdrops when isolating a subset, and open detailed records on demand.
   - Use proportional visuals (inline bars, sparklines, dumbbell comparisons, micro-point distributions, treemaps, heatmaps, topology diagrams) for scale, skew, trends, and structure; use aligned tables for exact lookup and auditing.
   - Check SVG/chart bounds for zero label overlap, state numerator/denominator/scope on every rate, keep counters equal to underlying data, and visually distinguish physical system facts, AI-maintained records, and human quotes/approvals.
5. **Color harmony, honest materiality & proportional visual space**:
   - Draw UI colors from official design-system scales and chart colors from published palettes (e.g. Apple system colors, Radix/shadcn, Observable 10, Okabe-Ito), coordinated around ~60% quiet neutral ground, ~30% low-chroma structural surfaces/fills, and ~10% full-strength accents; use `OKLab`/`OKLCH` interpolation for smooth gradients and quiet gray baselines for multi-series charts.
   - Build light-mode elevation with subtle off-white lightness steps rather than harsh `#FFFFFF`/`#000000` glare; use translucent blur only on floating overlays over real scrolling/rich content with verified `>= 4.5:1` text contrast.
   - Match every component's screen area to its information density and operational role—never transplant a storytelling rail onto an operations dashboard, duplicate an existing chart axis in a redundant half-screen panel, or leave adjacent panel weights lopsided.
<!-- /required-reading: frontend-design-principles -->

<!-- required-reading: frontend-engineering-baseline -->
## 3. Frontend Engineering & Interaction Baseline (Mandatory in Every Project)

### 3.1 Accessibility (WCAG 2.2 AA) & Multi-Device Ergonomics

- **Measured contrast**: Normal text `>= 4.5:1` (`>= 3:1` for text `>= 24px` or bold `>= 18.66px`); meaningful icons, `:focus-visible` rings, form borders, and chart marks `>= 3:1`. Measure mathematically, not by eye.
- **Not color alone**: Pair status colors with text labels, distinct shapes, or position.
- **Keyboard and focus**: Complete logical tab order with visible `:focus-visible` (`>= 2px`, `>= 3:1`) unobstructed by sticky chrome; modal overlays trap focus, close on `Escape`, and return focus to their trigger.
- **Targets, hover independence & reflow**: Desktop pointer targets `>= 24 x 24` CSS px; touch/mobile targets `40–44px` with no hover-only essential actions; usable at `200%` zoom and down to `320` CSS px without two-dimensional page scrolling (wide audit tables/diagrams may scroll inside their own local container).

### 3.2 Single-Source State, URL Sync & Async Lifecycle

- **URL reflects view state**: Sync tabs, filters, search, sort, pagination, and active selection to URL parameters or hash routes so reload, shared links, and Back/Forward work reliably.
- **Explicit state modeling & state matrix**: Use explicit finite states or discriminated unions instead of overlapping booleans (`isLoading && isError`). Handle `loading` (keep stale data visible during refresh; delay transient spinners `~150–300ms`), `empty` (plain cause + direct recovery button), `partial`, `error`, `offline`, `stale`, and `success`.
- **Concurrency, lazy chunks & mutations**: Cancel or ignore stale async responses, lock in-flight submit buttons, state exact impact before irreversible actions, and prefer undo when reversible. For lazy-loaded modules or content chunks, render an explicit error and manual retry state instead of re-triggering failed imports inside render loops, and decouple persisted-state validation from lazy bodies via a lightweight initial manifest so cold reloads never drop saved progress. Record explicit clear/downgrade tombstones when syncing mutable state across tabs or backends so deleted or reset entries do not resurrect on merge.

### 3.3 Semantic Markup, Platform Primitives, Rendering Layer & Forms

- **Native semantics & primitives**: Prefer native HTML (`button`, `a`, `label`, `dialog`, `table`, headings, landmarks), Web Platform capabilities (`Popover API`, `CSS Anchor Positioning`, `@container`, `@layer`, `View Transitions API`), and established accessible headless primitives before custom JS widgets.
- **Rendering layer**: Semantic DOM for text/forms/UI, SVG for bounded vector charts, Canvas 2D/WebGL only for tens of thousands of dynamic marks (always paired with accessible text/table fallbacks).
- **Forms & zero dead areas**: Bind every input to a visible `<label>` with seamless click targets across checkboxes/radios/rows, set accurate `type`/`inputmode`/`autocomplete`, **never block paste**, guard `Cmd/Ctrl + Enter` against CJK IME composition (`isComposing`), validate inline, keep typed input on failure, and focus the first invalid field.

### 3.4 Resilient Styling, Viewport Units & Interaction Physics

- **Three-layer CSS & themes**: Follow [architecture-and-modularity.md](architecture-and-modularity.md#css-modularity) (`tokens.css` -> `layout.css` -> component styles) with semantic theme tokens (dark-mode elevation via lighter surface steps).
- **Content-out sizing & viewport shells**: Let controls expand with longer translations and zoom (`@container` collapse instead of narrow fixed pixel widths); use `dvh` and `safe-area-inset` on full-height shells. For wide timelines or dense comparison matrices, prefer local horizontal container scrolling with sticky row/lane headers over crushing a 2D view into a cramped single-screen stack.
- **Performance, zero hover shift & purposeful motion**: Meet Core Web Vitals (`CLS < 0.1`, `INP < 200ms`, `LCP < 2.5s`), yield long client tasks (`scheduler.yield()` / Web Workers), and reserve space for media, bold active labels, and scrollbars (`scrollbar-gutter: stable`). Never render dynamic hover readouts inside wrapping flow chrome above charts/tables—use `pointer-events: none` floating tooltips or fixed-height slots with generous hit zones so hover causes `0px` layout shift. Give immediate visual feedback before commit, keep transitions interruptible, keep daily controls instant, limit purposeful `transform`/`opacity` transitions to `<= 200–300ms` (`ease-out` or spring), and honor `prefers-reduced-motion`.
<!-- /required-reading: frontend-engineering-baseline -->

<!-- required-reading: reference-practices -->
## 4. Reference Practices

Study these for the specific problem each solves; never transplant a reference's surface style onto an unrelated domain.

| Reference | Mechanism worth studying | Boundary to keep in mind |
|---|---|---|
| Edward Tufte (*Micro/Macro Readings*, *Tufte CSS*), Ben Shneiderman, Cleveland & McGill (1984), OEC Treemaps | High information density without clutter; Overview -> Zoom & Filter -> Details on Demand with live denominators and Focus+Context | Pair area/color encodings with exact numbers and drill-down records |
| Gwern (`sidenotes.js` / `extracts.js`), Andy Matuschak, Readwise Reader, Substack | Non-blocking TOC, collision-free aligned sidenotes, pointer-leave inline transclusion, and inline pop-in mobile degradation | Keep marginalia anchored and never dump narrow/mobile notes to section bottoms |
| Jef Raskin (*The Humane Interface*), Apple HIG | Spatial stability, recognition over recall, clear surface hierarchy | Adapt desktop chrome for touch viewports and URL navigation |
| Vercel Web Interface Guidelines, GOV.UK Design System | URL-synced state, form ergonomics, keyboard focus, plain copy | Derive visual identity from the project's own domain |
| IBM Carbon (tables), Linear, Stripe Docs, Radix / Base UI / React Aria | Dense table states, keyboard triage, accessible headless primitives, feedback-first interruptible motion | Avoid keyboard-only discovery or decorative motion on operational tools |
| Alan Cooper (*About Face*), Josef Albers, OKLab/OKLCH, W3C `clreq` | Application postures, perceptual color harmony, mixed CJK-Latin typography | Keep translucent overlays at verified `>= 4.5:1` text contrast |
<!-- /required-reading: reference-practices -->

<!-- required-reading: pre-delivery-ui-self-check -->
## 5. Pre-Delivery Live Browser Verification

Verify every created or modified frontend surface in a real browser before handoff:

1. **First-30-second clarity & 10x repeat action**: Purpose and main anomaly/action read immediately; repeating the core action 10 times causes zero row jumps or lost scroll position.
2. **Data clarity & signifiers**: Proportions and trends read visually alongside exact numbers; interactive controls look operable at rest; system facts, AI specs, and human quotes stay distinct.
3. **Measured accessibility**: Text contrast `>= 4.5:1` (large text, borders, focus rings, chart marks `>= 3:1`); full keyboard flow (`Tab`, `Enter`/`Space`, `Escape` focus return) with visible `:focus-visible`.
4. **URL, reload & async integrity**: Verify against a fresh port or clean cache context (avoiding stale in-memory tabs masking regressions); confirm cold reload, shared URL, Back/Forward query-parameter cleanup, reset/tombstone sync, and `loading`/`empty`/`error`/`stale` states behave cleanly under rapid input.
5. **Bare-URL multi-viewport scroll & interaction audit**: Open the **exact bare default URL or file path** users open (not only test query/hash URLs) across mobile (`360–390px`), half-screen desktop (`760–800px`), standard (`1280–1440px`), and wide (`1920px+`) widths plus `200%` zoom, checking `prefers-reduced-motion` and `0px` hover shift.
6. **Live scroll & eye-checked screenshots**: Scroll top, middle, and bottom and exercise real hover, hover-leave auto-dismiss, clicks, tabs, filters, drawers, sticky regions, and half-screen note reflow; inspect real screenshots by eye (and attach them when reporting UI work) to catch hover oscillation, stuck popovers, section-bottom note dumps, clipped labels, vertical 1-character CJK wrapping, or raw markup tokens.
<!-- /required-reading: pre-delivery-ui-self-check -->
