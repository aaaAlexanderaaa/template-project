---
id: ui.example-surface
domain: example
kind: surface-spec
summary: "{{Who uses this screen and what job it helps them complete}}"
promise: "{{What the user can always find, do, and trust on this screen}}"
owns:
  - "src/ui/example/**"
depends_on:
  - example.module
sources:
  - SRC-001
---

# {{Surface Title}}

## 1. Approval Gate & Design System Link

- **Design status**: `pending_owner_choice` when introducing a new product/visual direction or genuine workflow trade-off (present rendered visual previews/screenshots and plain trade-offs; keep `blocked` in `docs/work.toml` until chosen), or `approved` when executing routine screens and specialist UX/accessibility refinements inside an already approved `docs/design/DESIGN.md` (never invent fake A/B/C layout quizzes for specialist details).
- **Direction & basis**: {{Approved product/workflow direction (and rejected trade-offs if escalated) or specialist spatial rationale under `DESIGN.md`, plus `SRC-*` / `ADR-*` link}}
- **Project design system**: Follows `docs/design/DESIGN.md` (created from `templates/design-system.md`) {{note any surface-specific adaptation and why}}

## 2. Reader, Continuous Action Flow & Spatial Layout

- **Target user & opening questions**: {{User background, what they already know, and the exact question the view answers in the first 30 seconds}}
- **Primary focus & continuous action**: {{The single focal point and main repeated action—e.g. sequential triage, side-by-side comparison, focused reading, or form entry—and why the chosen spatial layout keeps context stable}}
- **Information layers & navigation back**: {{Summary / working / detail split (`docs/contracts/information-organization.md`), and how opened details preserve parent context and return paths}}

## 3. Data Presentation & Signal Separation

- **Visual encodings vs. tables**: {{Why specific domain quantities or structures use charts/proportion bars/diagrams vs aligned `tabular-nums` tables, with units and numerator/denominator/scope stated}}
- **Provenance & interactive signifiers**: {{How physical facts, AI records, and human approvals stay distinct, and how clickable/editable controls signal affordance without requiring hover}}

## 4. URL State, Async Lifecycle & Engineering Verification

- **URL parameters & state owner**: {{Single state owner and exact query/hash parameters synced for refresh, shared links, and browser Back/Forward}}
- **Complete state matrix**: {{`loading` (stale-while-revalidate / delayed spinner), `empty` (with recovery action), `partial`, `error` (cause + next step), `offline`/`stale`, and concurrency/submit safeguards}}
- **Style ownership & live verification**: {{Tokens consumed from `styles/tokens.css`; component styles scoped within `docs-policy.toml` line-budget reminders; verified in a live browser against `docs/contracts/frontend-and-visual-discipline.md#pre-delivery-ui-self-check` across target viewports, `200%` zoom, and full keyboard flow}}
