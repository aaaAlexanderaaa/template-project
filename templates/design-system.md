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
- **Owner aesthetic inputs & explicit dislikes**: {{Summary of owner preferences, brand constraints, and visual anti-patterns excluded from this product}}

## 2. Core Domain Objects & Dominant Interaction Model

- **Core objects & relationships**: {{The 3–5 real domain entities users inspect, compare, or edit, and how they relate}}
- **Chosen spatial & interaction model**: {{Why the primary workspace uses e.g. master-detail inspector, side-by-side comparison, single-column canvas, or canvas+margin notes—and which rejected options lost out}}
- **URL state & navigation contract**: {{Which view, filter, tab, or selection parameters live in the URL so refresh, deep links, and Back/Forward work predictably}}

## 3. Visual Direction, Typography & Semantic Tokens

- **Visual character & rationale**: {{Plain description of how the interface feels and *why* that fits the domain (e.g., high-contrast crisp borders for dense financial auditing; warm generous measure for long-form essays)}}
- **Typographic scale & hierarchy**: {{Font stacks (Latin/CJK/mono), size/weight steps separating primary focal points from metadata, line measure, and `tabular-nums` usage}}
- **Semantic color & surface tokens** (authoritative source for `styles/tokens.css`, measured for WCAG 2.2 AA `>= 4.5:1` text and `>= 3:1` control/mark contrast):
  - Surfaces: {{canvas, primary surface, elevated popover/modal, subtle hover}}
  - Ink roles: {{primary, secondary, muted, on-accent}}
  - Borders & focus: {{hairline divider, `>= 3:1` control border, `:focus-visible` ring}}
  - Semantic signals: {{primary action accent, ok, warning, error—always paired with text or shape}}
- **Spacing & sizing scale**: {{Base unit, container caps, pointer/touch target minimums (`>= 24px` desktop / `40–44px` touch)}}

## 4. Component Primitives, Data Visuals & Signifiers

- **Interactive primitives & signifiers**: {{Shared headless primitives or native elements used for dialogs, menus, drawers, tabs, and forms; how clickable, editable, and expandable controls signal interactivity at rest}}
- **Data presentation rules**: {{Which domain relationships use charts/proportions/diagrams vs aligned tables, and how provenance or staleness is shown}}
- **Motion & feedback rules**: {{Instant high-frequency actions vs short `ease-out` `transform`/`opacity` transitions, loading delay, and `prefers-reduced-motion` fallback}}
