---
name: frontend-design-engineering
description: Derive domain-grounded UI designs (DESIGN.md and surface specs) and execute resilient frontend engineering (URL-synced state, accessible primitives, form/async safeguards, multi-device ergonomics, and live browser audits), separating creative choices for the owner from mandatory engineering baselines.
---

# Frontend Design & Engineering

Use this skill when designing a new user interface from scratch, establishing a project's `DESIGN.md`, adding a complex interactive view, or auditing an existing frontend for UX and engineering gaps. It is self-contained and works in any repository.

## 1. Two Distinct, Tightly Coupled Jobs

Keep **frontend design** and **frontend engineering** distinct while connecting them through explicit artifacts:

- **Frontend Design (context-dependent)**: Decides *how the interface organizes space, guides attention, encodes data, and feels* based on the domain's objects, continuous user actions, target devices, and owner aesthetic preferences/dislikes. **Separate executive direction from specialist craft**: ask the owner *only* on genuine product or aesthetic trade-offs (audience priority, overall visual character, workflows that trade one capability for another)—always showing **rendered visual previews or screenshots** (including the current screen if one exists) in plain outcome terms; directly execute specialist UX improvements that have one clear professional answer (hierarchy order, non-jumping list inspection, proportion bars, resting signifiers, breakpoints) without turning them into text-only multiple-choice quizzes. Recorded in `DESIGN.md` (project-wide) and surface specs (per view).
- **Frontend Engineering (style-independent, mandatory baseline)**: Ensures *reliable, accessible, leak-free execution*—URL-synced state, race-safe async flows, mature accessible primitives, form safeguards, resilient layouts across pointer/touch viewports, and zero layout shift. Applied automatically on every build.
- **Conflict resolution**: Measurable engineering and ergonomic baselines always outrank stylistic preferences. When a requested palette, font size, or compact control fails contrast, keyboard reachability, or target-device hit areas, adjust the token or control to pass the baseline and explain plainly to the owner what changed and why.

Never jump straight from a feature prompt into CSS/JSX using a memorized dashboard or landing-page template.

---

## 2. Phase A — Frontend Design Derivation (Before Writing UI Code)

### Step 1: Ground the Domain, Posture, User Cadence & Device Reality
Write down four concrete facts before proposing layouts:
1. **Who arrives, with what posture & first question**: Identify the surface's application posture (`sovereign` long-session workspace, `transient` quick-invoke utility/dialog, `daemonic` quiet background monitor surfacing only on exceptions, or `embedded` host-conforming view) and the reader's opening 30-second question.
2. **Core domain objects (3–5 entities)**: Name the real entities, their scale (10 items vs. 10,000), and the key relationships among them (hierarchy, sequence, comparison, dependency, trend).
3. **Dominant continuous action**:
   - *Sequential triage* (inspecting 20+ rows in a row) -> favor stable list coordinates + side inspector or keyboard preview over jarring full-width accordion jumps.
   - *Side-by-side comparison* (diffing versions, comparing candidates) -> favor split panes or aligned comparison columns.
   - *Focused deep reading & cross-referencing* -> treat the viewport as a calm unified reading sheet (skip heavy boxed cards when margins hold structure); keep comfortable measure (`45–75` Latin / `25–40` CJK chars), `W3C clreq` CJK-Latin rhythm, `text-wrap: balance` on Latin headings only (avoid balancing CJK headings where short words split awkwardly), and `text-wrap: pretty` on prose; on wide screens use a non-blocking 3-column layout (persistent collapsible TOC + progress on left, prose in center, vertically aligned collision-free sidenotes & margin figures on right) plus zero-jump inline transclusion/hover previews that open without covering the current line and **auto-dismiss smoothly on pointer-leave** (plus outside click and `Escape`, never forcing readers to hunt for a close `×`); on **half-screen desktop (`~760–920px`) and mobile screens** degrade annotations to **inline pop-ins directly beneath the exact paragraph** (or bottom sheets) rather than dumping them at the bottom of the section or document.
   - *High-density observability & analytical exploration* -> never fake cleanliness by deleting data into sparse KPI cards; apply Tufte's *Micro/Macro Readings* and Shneiderman's *Overview First -> Zoom & Filter -> Details on Demand* with consistent global color semantics, orthogonal visual channels (a small set of distinct encodings per view rather than color repeating position), discrete semantic zoom for multi-level spaces, persistent live denominators (`N visible / total`), dimmed Focus-plus-Context backdrops when isolating an entity, and on-demand inspection drawers. For structuring large knowledge networks or multi-angle information systems before UI implementation, pair with the `information-architecture` skill.
   - *Quick data entry / configuration* -> favor sensible defaults, single-column clarity, and inline editing for frequent tweaks.
4. **Input, density & ambient constraints**: Desktop mouse+keyboard (`>= 24px` targets, compact density), touch/mobile (`40–44px` targets, zero hover-only content, virtual keyboard & `dvh` handling), or both; light vs. dark working environment; density scale (`compact`, `regular`, `spacious`) derived from one shared token family.

### Step 2: Incorporate Owner Preferences & Escalate Only Visual, Outcome-Level Trade-Offs
1. Read the owner's personal preference profile if one is provided (for example in the user's memory or session context), then the project's `DESIGN.md`, which records only this project's deviations from that profile and never copies it. Without a profile, check project docs and user context for stated preferences and explicit dislikes (for example: high data density vs. airy editorial pacing; crisp `1px` borders vs. soft surface elevation; banned marketing hero banners or duplicate stat cards).
2. **Never ask a non-frontend owner to picture layouts from text or rubber-stamp specialist craft**:
   - When establishing a new product's visual direction or facing a real product trade-off where two viable designs serve competing goals, show **rendered visual previews or real screenshots** (plus screenshots of the current UI if auditing) and state what each option gains and sacrifices in plain human terms.
   - When aligning visual direction with a non-designer owner (or responding to negative visual feedback such as "this palette feels wrong"), resist aimless one-off tweaks: start with **contrasting real-world cross-domain benchmarks or proven palettes across real components and scenes** (sized to the problem, using fast good/bad and exclusionary sorting), **summarize the kept and rejected choices aloud into a stronger rule**, then calibrate narrower variations inside the surviving region on **atomic official-token style tiles or interactive harmony/motion sandboxes** rather than AI-invented fake full-page mockups. Label key parameters in plain words—ground tone, typography, corner geometry, surface depth, density, palette source—derive across multiple scenes rather than one screen, and validate holistic harmony on real scrolling, interactive surfaces.
   - When fixing clear UX defects (flat hierarchy, jumping lists, missing proportion visuals, hidden affordances), apply the right professional solution directly and present rendered screenshots of the result for owner feedback.
3. Persist the project-wide visual language, semantic token pairs (verified for WCAG AA contrast), typographic scale, and component signifiers in `DESIGN.md` (or `docs/design/DESIGN.md`), and record each individual screen's handoff in its surface spec: (a) opening 30-second question and continuous action flow, (b) chosen visual encodings vs. aligned tables and signal provenance separation, (c) exact URL state parameters, and (d) the complete async/empty/error state matrix.

### Step 3: Diagnostic Adjustments When a UI Feels "Clean Yet Under-Considered"
Use these targeted fixes during design iteration or review:
- **Flat, monotonous hierarchy** (every text size sits within `12–16px`, nothing stands out): widen typographic contrast between primary conclusions/headings and secondary metadata; demote routine chrome so real anomalies carry visual weight.
- **Everything dumped into plain text tables**: identify where users actually judge *proportion, skew, trend, or topology* and introduce direct spatial encodings (inline proportion bars, sparklines, matrix heatmaps, or bounded diagrams) alongside exact `tabular-nums` values.
- **Hidden affordances** (clean to the point of ambiguity): give clickable rows, inline-editable fields, and expandable disclosures clear resting signifiers instead of forcing users to hunt with mouse hover.
- **Palette looks cheap, muddy, or unharmonized**: replace hand-mixed colors with a mature design system's official tokens and chart colors with a published data-visualization palette (for example Apple system colors, Radix or shadcn scales, Observable 10, Okabe-Ito), then tune whole-screen **60–30–10 area intensity** (quiet off-white ground, low-chroma large fills, full-strength focal accents, gray baseline series in multi-series charts) and use `OKLab`/`OKLCH` interpolation for smooth non-muddy gradients.
- **Fake glass, murky transparency, or dirty shadows**: reserve shadows for transient overlays rather than data cells; use translucent glass only on floating chrome over real scrolling/rich content with controlled diffusion and measured `>= 4.5:1` text contrast—never over busy unblurred copy and never faked on flat gradients.
- **Low-information "empty minimalism"** (looks tidy only because real records, context, and controls were stripped out): restore genuine Micro/Macro density (individual record distributions, small multiples, counterfactual dumbbell comparisons, persistent denominators, and Focus+Context drill-downs) while keeping chrome whisper-quiet.
- **Half-baked long-form reading shell** (double stacked headers, boxed white card wasting left margin, overlay TOC covering prose, drifted sidenotes, or mobile notes dumped at the bottom): collapse chrome to one light control layer, place non-blocking TOC in the left margin, align collision-free bidirectionally highlighted sidenotes in the right margin, add inline hover/tap transclusion for definitions, and degrade mobile notes to inline pop-ins or bottom sheets.
- **Lopsided space budget or transplanted shell** (a storytelling rail cargo-culted onto an operations dashboard, a half-screen summary bar duplicating the main chart's axis, or a dense visualization beside a sparse side list): remove redundant panels and size every component strictly to its information content and operational role.
- **Context loss across tabs**: keep object identity attached when drilling down, provide in-context previews or return breadcrumbs, and avoid splitting one workflow across mutually exclusive tabs unnecessarily.

---

## 3. Phase B — Frontend Engineering Execution

### 1. Single-Source State, Explicit State Modeling, URL Sync & Async Robustness
- **URL as state**: Sync active tabs, filters, search queries, sort order, pagination, and selected/expanded items to URL query parameters or hash routes so refresh, copied links, and browser Back/Forward work naturally.
- **Explicit state modeling & complete state matrix**: Model multi-step interactive flows with explicit finite states or discriminated unions rather than overlapping boolean flags (`isLoading && isError`). Implement `loading` (keep stale data visible during refresh; delay spinners `150–300ms` to avoid flicker), `empty` (plain cause + direct recovery button), `partial`, `error` (what failed + actionable next step), and `stale`/`offline`.
- **Race, lazy-chunk & submit guards**: Abort or ignore outdated responses when filters change quickly; lock in-flight submit controls against double-clicks; confirm blast radius before destructive mutations. On lazy-loaded chunks, surface an explicit error and manual retry button instead of re-calling failed imports inside render loops, validate persisted state against a lightweight initial manifest so cold reloads never wipe saved progress, and record clear/downgrade tombstones so reset values do not resurrect during sync.

### 2. Semantic HTML, Rendering Layer, Native Platform Primitives & Form Ergonomics
- Use native semantic elements (`<button>`, `<a>`, `<label>`, `<dialog>`, `<table>`, ordered headings) and modern Web Platform primitives (`Popover API`, `CSS Anchor Positioning`, `@container`, `@layer`, `View Transitions API`) first before adding heavy JS libraries.
- Choose the right rendering layer: semantic DOM for text/forms/UI, SVG for bounded vector charts, and Canvas 2D/WebGL only for tens of thousands of dynamic marks or spatial canvases (with accessible text/data fallbacks).
- Reuse established accessible headless primitives (such as Radix, Base UI, React Aria, or tested project primitives) for modals, dropdowns, drawers, tabs, and tooltips—never hand-roll ad-hoc `div` focus traps or viewport-collision positioning per feature.
- **Forms & zero dead areas**: Pair every input with a visible `<label>` sharing one seamless click target with checkboxes, radios, and menu/list rows (no dead gaps between interactive items); set accurate `type`, `inputmode`, and `autocomplete`; **never block paste**; support `Cmd/Ctrl + Enter` on textareas while guarding CJK IME composition (`isComposing`); show inline field errors, keep typed input, and focus the first invalid field on submit.

### 3. Resilient CSS Architecture, Multi-Viewport Layout & Interaction Physics
- **Three-layer styling**: Isolate semantic custom properties in `tokens.css` (enabling clean light/dark theme mapping and cross-surface density scaling without component edits), structural shells in `layout.css`, and component rules in colocated scoped files.
- **Content-out sizing**: Allow buttons, tabs, and badges to grow with longer translations and `200%` browser zoom (using `@container` progressive collapse rather than hardcoded narrow pixel widths that clip labels). Use `dvh` and `safe-area-inset` on full-height shells, and prefer local horizontal container scrolling with sticky row/lane headers for wide timelines or dense matrices instead of crushing 2D layouts into cramped vertical stacks.
- **Zero shift, INP & feedback-first motion**: Yield heavy client tasks (`scheduler.yield()` / Web Workers) to keep `INP < 200ms`, and reserve scrollbar (`scrollbar-gutter: stable`), media, and bold-label space (`0px` shift, zero hover font-weight jitter). Never inject dynamic hover readouts into wrapping flow bars above charts/tables (use `pointer-events: none` floating tooltips or fixed-height slots and generous hit targets on dense points so hovering never pushes targets away from the cursor). Give immediate 1:1 visual feedback before commit, keep transitions interruptible, keep high-frequency clicks instant, restrict purposeful transitions (`<= 200–300ms`) to `transform` and `opacity` with `ease-out` or spring physics, and honor `prefers-reduced-motion`.

---

## 4. Common Shortcuts to Reject

| Tempting shortcut | Required engineering / design action |
|---|---|
| "The happy path works on desktop; empty/error states and mobile can wait." | Ship all states (`loading`, `empty`, `error`, `stale`) and verify narrow/touch reflow in the same pass. |
| "Store active tab and filters in local component memory only." | Sync view-shaping state to the URL so refresh, sharing, and Back/Forward do not wipe user context. |
| "Copy a favorite template palette and 4-card header onto this new project." | Derive layout and visual tone from this domain's entities, action cadence, and approved `DESIGN.md`. |
| "Hide overflow issues with fixed pixel tab widths or mouse-only hover tooltips." | Size controls to content, collapse overflow cleanly via `@container`, and keep truncated details reachable by click/tap and keyboard. |

---

## 5. Live Browser Pre-Delivery Audit

Verify in a real rendered browser before marking frontend work complete:
1. **30-second clarity & 10x action test**: Primary purpose and focal point read immediately; repeating the main workflow 10 times causes zero disorienting jumps.
2. **Measured accessibility**: All active text/surface pairs `>= 4.5:1` (large text, control borders, focus rings, chart marks `>= 3:1`); full keyboard navigation (`Tab`, `Enter`/`Space`, `Escape` focus return) works with unobstructed `:focus-visible` rings.
3. **URL, reload & async integrity**: Test against a fresh port or clean cache context so stale tabs never mask changes; verify cold reload preserves persisted progress, Back/Forward clears stale query parameters, and rapid filter switching, clear/downgrade sync, and form error flows behave predictably.
4. **Bare-URL, multi-viewport, live scroll & interactive hover/click audit**: Open the **exact bare default URL or file path** a user opens (not only test query/hash URLs) and test `360–390px`, half-screen `760–800px`, `1280–1440px`, `1920px+`, and `200%` zoom, with `0px` hover/interaction layout shift and `prefers-reduced-motion` respected. Never sign off on a static `y=0` screenshot alone: scroll through top, middle, and bottom of the live page and exercise real pointer hover, hover-leave auto-dismiss, clicks, tabs, filters, drawers, sticky regions, and half-screen annotation reflow, inspecting screenshots by eye (and sharing them with the owner) to catch hover oscillation, stuck popovers, section-bottom note dumps, broken default routes, broken sticky behavior, fixed-pane misalignment, translucent contrast failures, single-character vertical CJK wrapping, raw markdown syntax in controls, or cramped spacing that automated DOM checks miss.
