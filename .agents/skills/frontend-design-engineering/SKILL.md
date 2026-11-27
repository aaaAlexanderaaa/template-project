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

### Step 1: Ground the Domain, User Cadence & Device Reality
Write down four concrete facts before proposing layouts:
1. **Who arrives & with what question**: First-time visitor orienting in 30 seconds, operator scanning anomalies every hour, researcher tracing evidence chains, or casual mobile user completing one task?
2. **Core domain objects (3–5 entities)**: Name the real entities, their scale (10 items vs. 10,000), and the key relationships among them (hierarchy, sequence, comparison, dependency, trend).
3. **Dominant continuous action**:
   - *Sequential triage* (inspecting 20+ rows in a row) -> favor stable list coordinates + side inspector or keyboard preview over jarring full-width accordion jumps.
   - *Side-by-side comparison* (diffing versions, comparing candidates) -> favor split panes or aligned comparison columns.
   - *Focused reading & cross-referencing* -> favor a comfortable prose measure (`45–75` Latin / `25–40` CJK chars) with adjacent sidenotes or non-disruptive popovers.
   - *Quick data entry / configuration* -> favor sensible defaults, single-column clarity, and inline editing for frequent tweaks.
4. **Input & ambient constraints**: Desktop mouse+keyboard (`>= 24px` targets, dense information), touch/mobile (`40–44px` targets, zero hover-only content, virtual keyboard & `dvh` handling), or both; light vs. dark working environment.

### Step 2: Incorporate Owner Preferences & Escalate Only Visual, Outcome-Level Trade-Offs
1. Check project docs and user context for stated aesthetic preferences and explicit dislikes (for example: high data density vs. airy editorial pacing; crisp `1px` borders vs. soft surface elevation; banned marketing hero banners or duplicate stat cards).
2. **Never ask a non-frontend owner to picture layouts from text or rubber-stamp specialist craft**:
   - When establishing a new product's visual direction or facing a real product trade-off where two viable designs serve competing goals, show **rendered visual mockups/screenshots** (plus screenshots of the current UI if auditing) and state what each option gains and sacrifices in plain human terms.
   - When fixing clear UX defects (flat hierarchy, jumping lists, missing proportion visuals, hidden affordances), apply the right professional solution directly and present rendered screenshots of the result for owner feedback.
3. Persist the project-wide visual language, semantic token pairs (verified for WCAG AA contrast), typographic scale, and component signifiers in `DESIGN.md` (or `docs/design/DESIGN.md`), and record each individual screen's handoff in its surface spec: (a) opening 30-second question and continuous action flow, (b) chosen visual encodings vs. aligned tables and signal provenance separation, (c) exact URL state parameters, and (d) the complete async/empty/error state matrix.

### Step 3: Diagnostic Adjustments When a UI Feels "Clean Yet Under-Considered"
Use these targeted fixes during design iteration or review:
- **Flat, monotonous hierarchy** (every text size sits within `12–16px`, nothing stands out): widen typographic contrast between primary conclusions/headings and secondary metadata; demote routine chrome so real anomalies carry visual weight.
- **Everything dumped into plain text tables**: identify where users actually judge *proportion, skew, trend, or topology* and introduce direct spatial encodings (inline proportion bars, sparklines, matrix heatmaps, or bounded diagrams) alongside exact `tabular-nums` values.
- **Hidden affordances** (clean to the point of ambiguity): give clickable rows, inline-editable fields, and expandable disclosures clear resting signifiers instead of forcing users to hunt with mouse hover.
- **Context loss across tabs**: keep object identity attached when drilling down, provide in-context previews or return breadcrumbs, and avoid splitting one workflow across mutually exclusive tabs unnecessarily.

---

## 3. Phase B — Frontend Engineering Execution

### 1. Single-Source State, URL Sync & Async Robustness
- **URL as state**: Sync active tabs, filters, search queries, sort order, pagination, and selected/expanded items to URL query parameters or hash routes so refresh, copied links, and browser Back/Forward work naturally.
- **Complete state matrix**: Implement `loading` (keep stale data visible during refresh; delay spinners `150–300ms` to avoid flicker), `empty` (plain cause + direct recovery button), `partial`, `error` (what failed + actionable next step), and `stale`/`offline`.
- **Race & submit guards**: Abort or ignore outdated responses when filters change quickly; lock in-flight submit controls against double-clicks; confirm blast radius before destructive mutations.

### 2. Semantic HTML, Accessible Primitives & Form Ergonomics
- Use native semantic elements (`<button>`, `<a>`, `<label>`, `<dialog>`, `<table>`, ordered headings) first.
- Reuse established accessible headless primitives (such as Radix, Base UI, React Aria, or tested project primitives) for modals, dropdowns, drawers, tabs, and tooltips—never hand-roll ad-hoc `div` focus traps or viewport-collision positioning per feature.
- **Forms**: Pair every input with a visible `<label>` sharing one click target with checkboxes/radios; set accurate `type`, `inputmode`, and `autocomplete`; **never block paste**; support `Cmd/Ctrl + Enter` on textareas while guarding CJK IME composition (`isComposing`); show inline field errors, keep typed input, and focus the first invalid field on submit.

### 3. Resilient CSS Architecture, Multi-Viewport Layout & Motion
- **Three-layer styling**: Isolate semantic custom properties in `tokens.css` (enabling clean light/dark theme mapping without component edits), structural shells in `layout.css`, and component rules in colocated scoped files.
- **Content-out sizing**: Allow buttons, tabs, and badges to grow with longer translations and `200%` browser zoom (using `@container` progressive collapse rather than hardcoded narrow pixel widths that clip labels). Use `dvh` and `safe-area-inset` on full-height shells.
- **Zero shift & restrained motion**: Reserve scrollbar (`scrollbar-gutter: stable`), media, and bold-label space (`0px` shift). Keep high-frequency operational clicks instant; restrict purposeful transitions (`<= 200ms`) to `transform` and `opacity` with `ease-out` entrances, and honor `prefers-reduced-motion`.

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
3. **URL & async integrity**: Reloading the URL and pressing Back/Forward preserve exact state; rapid filter switching and form error flows behave predictably.
4. **Viewport, zoom & real screenshot inspection**: Clean layout at `360px`, `768px`, `1280px`, `1920px+`, and `200%` zoom, with `0px` layout shift and `prefers-reduced-motion` respected. Capture actual browser screenshots and inspect them by eye (and share them with the owner) to catch single-character vertical CJK wrapping, raw markdown syntax in controls, or cramped spacing that automated overflow checks miss.
