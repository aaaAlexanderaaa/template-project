---
doc_type: contract
status: current
authority: normative
---

# Frontend Design, Engineering & Data Presentation Discipline

<!-- required-reading: frontend-layers -->
## 1. Frontend Design vs. Frontend Engineering, Their Handshake, and the Approval Gate

Frontend quality relies on two distinct, tightly coupled disciplines. Treating them as one blurs open design choices with non-negotiable engineering standards; separating them without a shared interface produces pretty mockups that break in real use or working code with unconsidered layouts.

| Layer | Role | Who decides | Authoritative artifact |
|---|---|---|---|
| **1. Product & visual direction** | Primary audience, overall visual character, owner preferences/dislikes, and genuine workflow trade-offs | Human owner, choosing from rendered visual previews & plain trade-offs | `docs/design/DESIGN.md` + `docs/design/<surface>.md` |
| **2. Specialist design craft** (Section 2) | Deriving spatial layout, focal hierarchy, resting signifiers, and data encodings from continuous user actions and target devices | Agent owns and executes directly (shown visually for owner feedback) | Recorded in `docs/design/` |
| **3. Engineering & ergonomic baseline** (Section 3) | Measurable accessibility, URL-synced state, async/form safeguards, component primitives, resilient CSS, and Core Web Vitals | Mandatory in every project (non-negotiable) | Verified in code and live browser |
| **4. Reference practices** (Section 4) | Proven products, design systems, and HCI research worth studying | Informative only | Cited for the mechanism they solve, never copied blindly |

- **Handshake between design and engineering**:
  - `docs/design/DESIGN.md` translates project-wide visual direction and interaction patterns directly into `styles/tokens.css` and shared layout rules.
  - Each `docs/design/<surface>.md` (`kind: surface-spec`) records a screen's reader task, continuous action flow, chosen data representation, URL state parameters, and full state matrix so engineering implements and verifies exact behavior.
- **Conflicts resolve upward**: Measurable engineering and usability baselines always outrank stylistic preferences. When an aesthetic preference fails contrast, keyboard reachability, or device ergonomics, adjust the token or control to pass the baseline and tell the owner plainly what changed and why.
- **Visual-first approval gate (real trade-offs only)**: Pause for explicit owner sign-off (`blocked` in `docs/work.toml`) when establishing a new product's overall visual direction or choosing between workflows with real product trade-offs—always showing **rendered visual previews or screenshots** (including the current screen when changing an existing UI) and stating plain outcomes rather than prose descriptions of pixel breakpoints or CSS terms. Execute obvious UX/hierarchy/ergonomic improvements directly and show the rendered screenshots for review rather than asking fake multiple-choice questions. Historical sketches or inherited UI files never count as consent.
- **Plain UI wording**: Match the repository's chosen language and translate internal enum values (`ready_for_check`, `stable`, `blocked`, `approved`) into ordinary words.
<!-- /required-reading: frontend-layers -->

<!-- required-reading: frontend-design-principles -->
## 2. Frontend Design Discipline (Deriving Space, Hierarchy & Data Form)

1. **Derive spatial structure from continuous user actions, not a fixed shell**:
   Start from [information-organization.md](information-organization.md#reader-task-first): name who arrives, what question they must answer first, how often they use the view, and what continuous action they perform:
   - **High-frequency triage or sequential inspection** (scanning dozens of alerts, tasks, or modules): keep list coordinates stable—prefer a persistent side inspector (master-detail) or keyboard-stepped preview when inline expansion would repeatedly push sibling rows up and down.
   - **Side-by-side comparison** (diffing versions, comparing configurations or metrics): keep compared items aligned in parallel panes or comparison columns rather than forcing sequential open-and-close memory work.
   - **Focused long-form reading** (specs, reports, code walkthroughs): hold comfortable line measure (`45–75` Latin characters, `25–40` CJK characters) and keep annotations or cross-references readable in context without losing scroll position.
   - **Quick entry or utility flows**: foreground required fields with sensible defaults and progressive disclosure for rare parameters.
   - **System orientation & overview**: follow a newcomer's comprehension order (`Purpose & Scope -> Runtime / Control Flow & Constraints -> Subsystems & Promises -> Active Decisions & Work -> Source Docs`).
2. **Visual hierarchy, typographic contrast, and clear signifiers**:
   - Establish one unmistakable primary focal point per view. Separate primary headings, key conclusions/anomalies, body copy, and secondary metadata with deliberate steps in size, weight, and spacing—avoid compressing every text role into a flat `1–2px` band where urgent blockers blend into routine labels.
   - Make interactive affordances obvious without hover hunting: clickable rows, editable fields, expandable disclosures, and links need clear visual signifiers at rest.
3. **Spatial consistency and recognition over recall**:
   Keep recurring navigation and primary actions in stable coordinates and unchanging order. Disable temporarily unavailable actions in place (stating why when helpful) rather than hiding or shuffling controls, and never rely on memorized shortcuts or hidden command palettes alone.
4. **Match data presentation to the relationship being read**:
   - Choose encodings by perceptual accuracy: position, then length, then angle/area, then color intensity (Cleveland & McGill, 1984).
   - Use **spatial or proportional visuals** (inline proportion bars, sparklines, treemaps, matrix heatmaps, topology diagrams) when the reader's primary job is spotting scale imbalance, distribution skew, trends, or dependency bottlenecks; use **aligned tables** (`font-variant-numeric: tabular-nums`) when the job is exact lookup, sorting, or row-by-row auditing.
   - Verify rendered SVG/chart bounds so labels never clip or overlap. State numerator, denominator, and scope beside every rate, keep every counter and badge equal to the underlying data, and visually separate **physical repository/system facts**, **AI-maintained records**, and **human approvals/quotes**.
5. **Intentional craft and restraint**:
   Every border, surface layer, color accent, and transition must earn its place by clarifying grouping (Gestalt proximity and alignment before boxes), hierarchy, or system status.
<!-- /required-reading: frontend-design-principles -->

<!-- required-reading: frontend-engineering-baseline -->
## 3. Frontend Engineering & Interaction Baseline (Mandatory in Every Project)

### 3.1 Accessibility (WCAG 2.2 Level AA) & Multi-Device Ergonomics

- **Measured contrast**: Normal text `>= 4.5:1` against its actual surface (`>= 3:1` for text `>= 24px` or bold `>= 18.66px`); meaningful icons, `:focus-visible` rings, form control borders, and chart marks `>= 3:1`. Measure token pairs mathematically rather than judging by eye.
- **Never rely on color alone**: Pair status colors with text labels, distinct shapes, or structural position.
- **Keyboard and focus**: Every interactive control works via keyboard in a logical tab order with a visible `:focus-visible` indicator (`>= 2px`, `>= 3:1` contrast) never obscured by sticky headers or footers. Overlays trap focus while open when modal, close on `Escape`, and restore focus to their trigger.
- **Input-matched targets & hover independence**: Pointer targets on desktop interfaces measure at least `24 x 24` CSS px; touch-capable or mobile interfaces provide comfortable finger targets (`40–44px` recommended) and never trap essential actions or truncated text behind mouse-only `:hover`.
- **Zoom and reflow**: Usable at `200%` browser zoom and reflows cleanly down to a `320` CSS px viewport without two-dimensional page scrolling; multi-column comparison tables and spatial diagrams may scroll horizontally inside their own local container when hiding columns would harm comparison.

### 3.2 Single-Source State, URL Synchronization & Async Lifecycle

- **URL reflects view state**: Sync view-shaping state—active tab/sub-view, filters, search query, sort, pagination, and selected/expanded target—into URL parameters or hash routes so page refresh, shared links, and browser Back/Forward navigation work predictably.
- **Complete state matrix**: Design and implement `loading`, `empty`, `partial`, `error`, `offline`, `stale`, and `success` states for every data view. Keep existing data visible during background refresh (stale-while-revalidate) and delay transient spinners (`~150–300ms`) to prevent flash-of-loading on fast responses; give empty states a plain explanation and a direct recovery action (such as clearing filters).
- **Concurrency & mutation safety**: Cancel or ignore stale out-of-order async responses when filters or tabs change rapidly. Disable or guard in-flight submit buttons against double submission, state exact blast radius before irreversible actions, and prefer undo on reversible ones.

### 3.3 Semantic Markup, Component Primitives & Form Safeguards

- **Native semantics & mature primitives**: Use native HTML elements (`button`, `a`, `label`, `dialog`, `table`, ordered headings, landmarks) first. For composite interactive widgets (modals, popovers, dropdowns, drawers, tabs, comboboxes), reuse the project's established accessible headless primitives rather than hand-rolling fragile `div` click/keydown listeners on each screen.
- **Form usability**: Bind every input to a visible `<label>` (sharing one click hit-area with checkboxes/radios so there are no dead zones), set accurate `type`, `inputmode`, and `autocomplete` attributes, and **never block paste** (`onPaste`). Support `Cmd/Ctrl + Enter` on multi-line textareas without misfiring during CJK input method (IME) composition. Validate inline next to the field, preserve user input on failure, and move focus to the first invalid field on submit.

### 3.4 Resilient Styling, Viewport Units & Purposeful Motion

- **Layered tokens & theme readiness**: Follow [architecture-and-modularity.md](architecture-and-modularity.md#css-modularity) (`tokens.css` -> `layout.css` -> component-scoped styles). Define semantic color and surface tokens so themes (such as light and dark color schemes, where dark mode conveys elevation through lighter surface steps rather than dark drop shadows) can evolve without rewriting components.
- **Content-out flexibility & viewport stability**: Let tabs, buttons, and chips size naturally to their text and locale expansion (using `@container` queries and overflow menus when space runs out) rather than hardcoding narrow pixel widths that clip translations or enlarged system fonts. Use dynamic viewport units (`dvh` rather than `100vh`) with `safe-area-inset` padding on full-height shells so mobile browser bars and virtual keyboards never trap scroll regions.
- **Performance & restrained motion**: Meet Core Web Vitals (`CLS < 0.1`, `INP < 200ms`, `LCP < 2.5s`), reserving space for late-loading media, bold active labels, and scrollbars (`scrollbar-gutter: stable`). Keep high-frequency daily actions instant; when motion clarifies spatial origin or state change, animate only compositor properties (`transform`, `opacity`) under `200ms` with decelerating `ease-out` entrances, and honor `prefers-reduced-motion`.
<!-- /required-reading: frontend-engineering-baseline -->

<!-- required-reading: reference-practices -->
## 4. Reference Practices

Study these for the specific design or engineering problem they solve; never copy a reference's surface aesthetic onto an unrelated domain without justification.

| Reference | Mechanism worth studying | Boundary to keep in mind |
|---|---|---|
| Edward Tufte (*The Visual Display of Quantitative Information*), Cleveland & McGill (1984), OEC Treemaps | Matching visual encoding to quantitative relationships; high data-ink ratio; side-by-side context | Area/color encodings trade exact lookup precision for macro structure—pair with exact numbers on demand |
| Jef Raskin (*The Humane Interface*), Apple Human Interface Guidelines | Spatial stability, recognition over recall, clear surface hierarchy | Desktop chrome conventions require adaptation for touch viewports and web URL navigation |
| Vercel Web Interface Guidelines, GOV.UK Design System | URL-synced state, form ergonomics, keyboard focus, plain accessible copy | Apply the behavioral rules while deriving visual identity from the project's own domain |
| IBM Carbon (data tables), Linear, Stripe Docs, Readwise Reader | Dense table states, keyboard-friendly triage, long-form reading measure with contextual notes | Avoid keyboard-only discovery or marketing layouts on utility screens |
| Radix UI / Base UI / React Aria, Emil Kowalski's motion principles | Accessible headless interaction primitives; frequency-tested, `ease-out` compositor transitions | Skip decorative motion on high-frequency operational controls |
<!-- /required-reading: reference-practices -->

<!-- required-reading: pre-delivery-ui-self-check -->
## 5. Pre-Delivery Design & Engineering Self-Check

Before handing back any created or modified frontend surface, verify on the live rendered UI in a real browser:

**Design check (task fit, hierarchy & data clarity)**

1. **First-30-second comprehension & focal point**: A first-time reader can tell within 30 seconds what the view is for, spot the primary conclusion or blocker immediately, and complete the main task.
2. **Continuous action ergonomics**: Repeating the view's main action 10 times in a row (triage, comparison, filtering, reading, form entry) keeps context stable without jarring row jumps or lost scroll position.
3. **Data form & signifiers**: Proportions, trends, and structures use encodings that read faster than raw text; interactive elements look clearly operable without hover guesswork; physical facts, AI records, and human approvals stay distinct.

**Engineering check (measure and test, do not eyeball)**

4. **Contrast, keyboard & focus**: Every active text/surface pair measures `>= 4.5:1` (large text and meaningful marks/borders `>= 3:1`); full keyboard flow works (`Tab`, `Enter`/`Space`, `Escape` focus return) with unobstructed `:focus-visible` outlines.
5. **URL state & async lifecycle**: Refreshing the page, sharing the URL, and clicking browser Back/Forward preserve active view/filter/selection state; `loading`, `empty`, `error`, and `stale` states render cleanly with accurate counts and race-safe updates.
6. **Multi-viewport, zoom & visual screenshot inspection**: Tested across mobile/narrow (`360–540px`), split (`800px`), standard (`1280px`), and wide (`1920px+`) widths plus `200%` zoom—zero clipped labels, zero horizontal page overflow, touch-safe targets where applicable, `prefers-reduced-motion` honored, and `0px` layout shift. Capture and visually inspect real browser screenshots (attaching them when reporting UI work to the owner) to catch vertical 1-character CJK column wrapping, raw markup tokens, or cramped spacing that numeric DOM checks miss.
<!-- /required-reading: pre-delivery-ui-self-check -->
