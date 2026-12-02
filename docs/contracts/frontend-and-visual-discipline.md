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
- **Owner preference profile and project deviations**: Before frontend design work, read the owner's personal preference profile when one is provided (for example in the user's memory or session context). `docs/design/DESIGN.md` records only where this project deviates from that profile and why, rather than copying the profile into the repository.
- **Conflicts resolve upward**: Measurable engineering and usability baselines always outrank stylistic preferences. When an aesthetic preference fails contrast, keyboard reachability, or device ergonomics, adjust the token or control to pass the baseline and tell the owner plainly what changed and why.
- **Visual-first approval gate (real trade-offs only)**: Pause for explicit owner sign-off (`blocked` in `docs/work.toml`) when establishing a new product's overall visual direction or choosing between workflows with real product trade-offs—always showing **rendered visual previews or screenshots** (including the current screen when changing an existing UI) and stating plain outcomes rather than prose descriptions of pixel breakpoints or CSS terms. Execute obvious UX/hierarchy/ergonomic improvements directly and show the rendered screenshots for review rather than asking fake multiple-choice questions. Historical sketches or inherited UI files never count as consent.
- **Real-world benchmarks, atomic calibration & live validation for visual direction**: When a non-designer owner chooses a visual direction, start with real-world cross-domain product screenshots (using rapid gut selection and exclusionary sorting to separate genuine anchors from rejected styles), then calibrate raw choices on atomic official-token style tiles or interactive harmony/motion sandboxes rather than AI-invented fake full-page mockups. Label key parameters in plain words (ground tone, typography, corner geometry, surface depth, density, palette source), derive a project-wide system across multiple postures and scenes rather than a single screen, and validate holistic harmony on real scrolling, interactive surfaces before locking `DESIGN.md`.
- **Plain UI wording**: Match the repository's chosen language and translate internal enum values (`ready_for_check`, `stable`, `blocked`, `approved`) into ordinary words.
<!-- /required-reading: frontend-layers -->

<!-- required-reading: frontend-design-principles -->
## 2. Frontend Design Discipline (Deriving Space, Hierarchy & Data Form)

1. **Derive spatial structure from application posture and continuous user actions, not a fixed shell**:
   Start from [information-organization.md](information-organization.md#reader-task-first): name who arrives, what question they must answer first, the surface's **application posture** (`sovereign` long-session workspace, `transient` quick-invoke utility/dialog, `daemonic` quiet background monitor surfacing only on exceptions, or `embedded` host-conforming view), and what continuous action they perform:
   - **High-frequency triage or sequential inspection** (scanning dozens of alerts, tasks, or modules): keep list coordinates stable—prefer a persistent side inspector (master-detail) or keyboard-stepped preview when inline expansion would repeatedly push sibling rows up and down.
   - **Side-by-side comparison** (diffing versions, comparing configurations or metrics): keep compared items aligned in parallel panes or comparison columns rather than forcing sequential open-and-close memory work.
   - **Focused long-form & deep reading** (specs, research essays, reports, code walkthroughs): treat the whole viewport as a calm unified reading sheet rather than trapping prose in heavy boxed cards when margins carry structure. Hold comfortable line measure (`45–75` Latin characters, `25–40` CJK characters), pair a single restrained control layer with non-blocking wide-screen marginalia (persistent collapsible TOC + progress in the left margin; aligned, collision-free, bidirectionally highlighted sidenotes and margin figures in the right margin), provide zero-jump inline transclusion/hover previews that open without covering the current line and **auto-dismiss cleanly on pointer-leave** (plus outside click and `Escape`—never forcing readers to hunt for a close `×` button), and degrade cleanly on **half-screen desktop (`~760–920px`) and mobile viewports** into **inline pop-ins directly beneath the exact paragraph** (or bottom sheets) rather than dumping annotations to the bottom of the section or document.
   - **Quick entry or utility flows**: foreground required fields with sensible defaults and progressive disclosure for rare parameters.
   - **System orientation & overview**: follow a newcomer's comprehension order (`Purpose & Scope -> Runtime / Control Flow & Constraints -> Subsystems & Promises -> Active Decisions & Work -> Source Docs`).
   - **Cross-surface density & mood scaling**: Share one primitive token family across views while scaling spacing density (`compact` for dense tools, `regular` for standard/mobile, `spacious` for reading/showcases) and surface mood (keeping drop shadows on transient overlays rather than data cells).
2. **Visual hierarchy, typographic contrast, CJK-Latin craft, and clear signifiers**:
   - Establish one unmistakable primary focal point per view. Separate primary headings, key conclusions/anomalies, body copy, and secondary metadata with deliberate steps in size, weight, and spacing—avoid compressing every text role into a flat `1–2px` band where urgent blockers blend into routine labels.
   - Follow mixed CJK-Latin typesetting discipline (`W3C clreq` spacing and visual weight balance), apply `text-wrap: balance` on headings and `text-wrap: pretty` on prose to avoid single-word orphans, and apply `font-variant-numeric: tabular-nums` to aligned metrics.
   - Make interactive affordances obvious without hover hunting: clickable rows, editable fields, expandable disclosures, and links need clear visual signifiers at rest.
3. **Spatial consistency and recognition over recall**:
   Keep recurring navigation and primary actions in stable coordinates and unchanging order. Disable temporarily unavailable actions in place (stating why when helpful) rather than hiding or shuffling controls, and never rely on memorized shortcuts or hidden command palettes alone.
4. **Match data presentation to the relationship being read & preserve high-density observability**:
   - Choose encodings by perceptual accuracy: position, then length, then angle/area, then color intensity (Cleveland & McGill, 1984). Assign visual variables orthogonally so each active channel carries one distinct meaning (position for the primary stable axis, containment for hierarchy, lines for cross-group links, ordered channels such as lightness/fill/area for ordered attributes, and hue/shape for unordered categories—keeping a small set of non-overlapping channels per view and avoiding hue that repeats position). For multi-level hierarchies, prefer discrete semantic zoom (adapting visual form and labels as space grows) over disconnected page jumps that break spatial orientation.
   - **High information density with low cognitive load**: Never fake simplicity by stripping out real information density into sparse summary cards. Follow Tufte's *Micro/Macro Readings* (let macro patterns emerge from individual records or dense small multiples) and Shneiderman's *Overview First -> Zoom & Filter -> Details on Demand*: keep consistent global semantic coordinates, show exact live denominators (`N visible / total`), retain dimmed **Focus-plus-Context** backdrops when zooming into a subset, and slide granular inspection drawers open on demand so underlying observability remains intact without clutter.
   - Use **spatial or proportional visuals** (inline proportion bars, sparklines, dumbbell comparisons, micro-point distributions, treemaps, matrix heatmaps, topology diagrams) when the reader's primary job is spotting scale imbalance, distribution skew, counterfactual deltas, trends, or dependency bottlenecks; use **aligned tables** (`font-variant-numeric: tabular-nums`) when the job is exact lookup, sorting, or row-by-row auditing.
   - Verify rendered SVG/chart bounds so labels never clip or overlap. State numerator, denominator, and scope beside every rate, keep every counter and badge equal to the underlying data, and visually separate **physical repository/system facts**, **AI-maintained records**, and **human approvals/quotes**.
5. **Holistic visual harmony, perceptual color craft, and honest materiality**:
   Every border, surface layer, color accent, and transition must earn its place by clarifying grouping (Gestalt proximity and alignment before boxes), hierarchy, or system status.
   - **Official scales coordinated for whole-screen harmony**: Take interface colors from a mature design system's official tokens and chart colors from a published data-visualization palette (for example Apple system colors, Radix or shadcn scales, Observable 10, Okabe-Ito) rather than hand-mixed hexes; then coordinate intensity and area ratio across the entire composition (~60% quiet neutral ground, ~30% low-chroma structural surfaces and large fills, ~10% full-strength accents). Use perceptually uniform `OKLab`/`OKLCH` interpolation for smooth non-muddy gradients and tonal ramps; keep baseline multi-series data quiet gray so primary series harmonize with the page accent, stepping down large filled areas while letting thin lines and focal marks carry full intensity.
   - **Optical balance & honest materiality**: Build light-mode elevation with subtle off-white canvas-to-surface lightness steps and optical weight/alignment adjustments rather than harsh `#FFFFFF`/`#000000` glare or heavy shadows on data cells. Use translucent/frosted glass only on floating overlays passing over real scrolling or rich content with controlled diffusion and verified `>= 4.5:1` text contrast—never over busy unblurred text and never faked over flat gradients.
   - **Visual space proportional to information density & role**: Every component's visual area must earn its space from its information content and operational purpose—never transplant a storytelling narrative shell onto an operations dashboard, never duplicate an existing axis as a half-screen redundant summary panel, and keep adjacent panel visual weight proportional to the information each panel carries.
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
- **Explicit state modeling & complete state matrix**: Model multi-step or concurrent workflows with explicit finite states or discriminated unions rather than overlapping boolean flags (such as `isLoading && isError`) so impossible states cannot occur. Design and implement `loading`, `empty`, `partial`, `error`, `offline`, `stale`, and `success` states for every data view. Keep existing data visible during background refresh (stale-while-revalidate) and delay transient spinners (`~150–300ms`) to prevent flash-of-loading on fast responses; give empty states a plain explanation and a direct recovery action (such as clearing filters).
- **Concurrency & mutation safety**: Cancel or ignore stale out-of-order async responses when filters or tabs change rapidly. Disable or guard in-flight submit buttons against double submission, state exact blast radius before irreversible actions, and prefer undo on reversible ones.

### 3.3 Semantic Markup, Rendering Layer, Native Platform Primitives & Form Safeguards

- **Native semantics, platform primitives & headless foundations**: Use native HTML elements (`button`, `a`, `label`, `dialog`, `table`, ordered headings, landmarks) and native Web Platform capabilities (`Popover API`, `CSS Anchor Positioning`, `@container`, `@layer`, `View Transitions API`) first before adding heavy JS libraries. For composite interactive widgets (modals, popovers, dropdowns, drawers, tabs, comboboxes), reuse the project's established accessible headless primitives rather than hand-rolling fragile `div` click/keydown listeners on each screen.
- **Right rendering layer for scale**: Use semantic DOM for text, forms, and standard UI; SVG for bounded vector charts and icons; and Canvas 2D/WebGL only for tens of thousands of dynamic elements, maps, or spatial canvases (always pairing with accessible text/table fallbacks).
- **Form usability & zero dead areas**: Bind every input to a visible `<label>` (sharing one seamless click hit-area with checkboxes, radios, and menu/list rows so there are no dead gaps between items), set accurate `type`, `inputmode`, and `autocomplete` attributes, and **never block paste** (`onPaste`). Support `Cmd/Ctrl + Enter` on multi-line textareas without misfiring during CJK input method (IME) composition. Validate inline next to the field, preserve user input on failure, and move focus to the first invalid field on submit.

### 3.4 Resilient Styling, Viewport Units & Purposeful Interaction Physics

- **Layered tokens & theme readiness**: Follow [architecture-and-modularity.md](architecture-and-modularity.md#css-modularity) (`tokens.css` -> `layout.css` -> component-scoped styles). Define semantic color and surface tokens so themes (such as light and dark color schemes, where dark mode conveys elevation through lighter surface steps rather than dark drop shadows) can evolve without rewriting components.
- **Content-out flexibility & viewport stability**: Let tabs, buttons, and chips size naturally to their text and locale expansion (using `@container` queries and overflow menus when space runs out) rather than hardcoding narrow pixel widths that clip translations or enlarged system fonts. Use dynamic viewport units (`dvh` rather than `100vh`) with `safe-area-inset` padding on full-height shells so mobile browser bars and virtual keyboards never trap scroll regions.
- **Performance, zero hover shift, feedback-first physics & restrained motion**: Meet Core Web Vitals (`CLS < 0.1`, `INP < 200ms`, `LCP < 2.5s`), yielding long client tasks (`scheduler.yield()` or Web Workers) and reserving space for late-loading media, bold/active labels (zero hover font-weight jitter), and scrollbars (`scrollbar-gutter: stable`). Never render dynamic hover readouts inside wrapping flow chrome above charts or tables (which shifts targets out from under the cursor into an oscillation loop); use `pointer-events: none` floating tooltips or fixed-height reserved slots and generous clickable hit zones on dense chart marks. Apply **feedback first, then commit** (immediate visual press/drag response before completion) and keep transitions interruptible. Keep high-frequency daily actions instant; when motion clarifies spatial origin or state change, animate only compositor properties (`transform`, `opacity`) under `200–300ms` with `ease-out` or spring physics, and honor `prefers-reduced-motion`.
<!-- /required-reading: frontend-engineering-baseline -->

<!-- required-reading: reference-practices -->
## 4. Reference Practices

Study these for the specific design or engineering problem they solve; never copy a reference's surface aesthetic onto an unrelated domain without justification.

| Reference | Mechanism worth studying | Boundary to keep in mind |
|---|---|---|
| Edward Tufte (*Envisioning Information* Micro/Macro Readings & *Tufte CSS*), Ben Shneiderman (*Information-Seeking Mantra*), Cleveland & McGill (1984), OEC Treemaps | High information density without clutter; letting macro patterns emerge from individual records; Overview -> Zoom & Filter -> Details on Demand with live denominators and Focus+Context | Area/color encodings trade exact lookup precision for macro structure—pair with exact numbers and drill-down records on demand |
| Gwern (`sidenotes.js` / `extracts.js`), Andy Matuschak, Readwise Reader, Substack | Three-column deep-reading ergonomics: non-blocking TOC, vertically aligned collision-free sidenotes, zero-jump inline transclusion previews, and mobile inline pop-in / bottom-sheet degradation | Keep wide-screen marginalia synchronized with anchors and never regress narrow/mobile web notes into disruptive bottom endnotes |
| Jef Raskin (*The Humane Interface*), Apple Human Interface Guidelines | Spatial stability, recognition over recall, clear surface hierarchy | Desktop chrome conventions require adaptation for touch viewports and web URL navigation |
| Vercel Web Interface Guidelines, GOV.UK Design System | URL-synced state, form ergonomics, keyboard focus, plain accessible copy | Apply the behavioral rules while deriving visual identity from the project's own domain |
| IBM Carbon (data tables), Linear, Stripe Docs, Readwise Reader | Dense table states, keyboard-friendly triage, long-form reading measure with contextual notes | Avoid keyboard-only discovery or marketing layouts on utility screens |
| Radix UI / Base UI / React Aria, Emil Kowalski & Rauno Freiberg's craft principles | Accessible headless interaction primitives; feedback-first, interruptible, `ease-out`/spring transitions with zero dead areas | Skip decorative motion on high-frequency operational controls |
| Alan Cooper (*About Face*), Josef Albers (*Interaction of Color*), OKLab/OKLCH, W3C `clreq` | Application postures (sovereign/transient/daemonic/embedded); perceptual color harmony & non-muddy gradients; mixed CJK-Latin typesetting | Tune translucency and surface layering for verified text legibility (`>= 4.5:1`) across moving backgrounds |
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
6. **Multi-viewport, bare-URL, live scroll & interactive hover/click audit**: Verify by opening the **exact bare default URL or file path** a user actually opens (never relying only on test query or hash parameters that hide broken default routing), across mobile (`360–390px`), half-screen desktop (`760–800px`), standard (`1280–1440px`), and wide (`1920px+`) widths plus `200%` zoom—zero clipped labels, zero horizontal page overflow, touch-safe targets where applicable, `prefers-reduced-motion` honored, and `0px` hover/interaction layout shift. Do not stop at a static `y=0` capture: scroll through top, middle, and bottom of the live page and exercise real pointer hover, hover-leave auto-dismiss, clicks, tabs, filters, drawers, sticky regions, and half-screen annotation reflow, inspecting real screenshots by eye (and attaching them when reporting UI work to the owner) to catch hover oscillation, stuck popovers, section-bottom note dumps, broken sticky behavior, fixed-pane misalignment, translucent contrast failures, vertical 1-character CJK column wrapping, raw markup tokens, or cramped spacing that automated DOM checks miss.
<!-- /required-reading: pre-delivery-ui-self-check -->
