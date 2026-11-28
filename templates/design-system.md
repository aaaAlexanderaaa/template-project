---
doc_type: design-system
status: draft
authority: normative
---

# {{Project Name}} — Design System & Interaction Model

Copy this template to `docs/design/DESIGN.md` when a project introduces a user interface. When escalating overall product/visual direction options to the owner, always present rendered visual previews or live screenshots (including current-screen screenshots when redesigning an existing UI) framed in plain business/aesthetic trade-offs (`docs/work.toml` stays `blocked` until chosen), while owning specialist UX craft and engineering baselines directly. Change `status` to `current` once the overall direction is approved. `DESIGN.md` is the handshake between frontend design decisions and `styles/tokens.css` / shared components.

## 1. Approval Status, Audience & Device Context

- **Approval status & source**: `pending_owner_choice` — {{replace with `approved` and link to `SRC-*` / `ADR-*` once settled}}
- **Primary users & usage cadence**: {{Who uses this product, what domain background they have, and whether sessions are brief lookups, daily multi-hour operations, or deep reading}}
- **Target devices & environment**: {{Desktop pointer+keyboard, mobile/tablet touch, or both; expected viewport range; light/dark ambient environment}}
- **Deviations from the owner's preference profile**: {{Where the owner's personal preference profile lives, if one exists (it stays outside this repository); record only where this project departs from it and why, plus project-specific brand constraints, without copying the profile}}

## 2. Core Domain Objects & Dominant Interaction Model

- **Core objects & relationships**: {{The 3–5 real domain entities users inspect, compare, or edit, and how they relate}}
- **Application posture & chosen spatial model**: {{Surface posture (`sovereign`, `transient`, `daemonic`, or `embedded`), why the primary workspace uses e.g. master-detail inspector, side-by-side comparison, single-column canvas, or canvas+margin notes, and which rejected options lost out}}
- **URL state, state modeling & navigation contract**: {{Which view, filter, tab, or selection parameters live in the URL, and any finite states/discriminated unions used for multi-step flows}}

## 3. Visual Direction, Typography & Semantic Tokens

- **Visual character, density scaling & rationale**: {{Plain description of how the interface feels and *why* that fits the domain, plus density tiers (`compact`/`regular`/`spacious`) and cross-surface mood adjustments from one shared primitive scale}}
- **Typographic scale & hierarchy**: {{Font stacks (Latin/CJK/mono), size/weight steps separating primary focal points from metadata, `W3C clreq` CJK-Latin rhythm, `text-wrap: balance/pretty`, line measure, and `tabular-nums` usage}}
- **Semantic color, harmony & surface tokens** (authoritative source for `styles/tokens.css`, measured for WCAG 2.2 AA `>= 4.5:1` text and `>= 3:1` control/mark contrast):
  - Palette source & harmony rule: {{Official design-system token scale and published chart palette, `OKLab`/`OKLCH` gradient policy, ~60–30–10 area-intensity split, and honest materiality / translucency boundaries}}
  - Surfaces: {{off-white canvas, primary surface, elevated popover/modal, subtle hover}}
  - Ink roles: {{primary, secondary, muted, on-accent}}
  - Borders & focus: {{hairline divider, `>= 3:1` control border, `:focus-visible` ring}}
  - Semantic signals: {{primary action accent, ok, warning, error—always paired with text or shape}}
- **Spacing & sizing scale**: {{Base unit, container caps, pointer/touch target minimums (`>= 24px` desktop / `40–44px` touch)}}

## 4. Component Primitives, Rendering Layer, Data Visuals & Interaction Physics

- **Interactive primitives, rendering layer & signifiers**: {{Native HTML/Web Platform primitives (`Popover API`, `CSS Anchor Positioning`, `@container`) and shared headless primitives; DOM vs SVG vs Canvas/WebGL boundaries; how clickable, editable, and expandable controls signal interactivity at rest with zero dead areas}}
- **Data presentation & high-density observability rules**: {{Which domain relationships use Micro/Macro record distributions, small multiples, dumbbell comparisons, charts, or aligned tables; persistent live denominators (`N visible / total`), Focus-plus-Context dimming, gray-baseline vs focal intensity, and provenance separation}}
- **Deep-reading & marginalia contract** (for long-form/doc surfaces): {{Unified reading sheet vs cards, non-blocking left TOC + progress, aligned collision-free right sidenotes, pointer-leave auto-dismissing inline concept transclusion (no `×` hunt), and half-screen (`~760–920px`) + mobile inline pop-in directly beneath the paragraph}}
- **Motion & feedback rules**: {{Feedback-first response before commit, instant high-frequency actions, interruptible `transform`/`opacity` transitions (`<= 200–300ms`), loading delay, `0px` hover shift (`pointer-events: none` floating readouts, zero font-weight jitter), and `prefers-reduced-motion` fallback}}
