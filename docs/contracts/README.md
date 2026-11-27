# Normative Engineering Contracts

Active engineering discipline is organized into focused contracts:

1. [collaboration-and-governance.md](collaboration-and-governance.md) — Human vs
   engineering decision authority, three-perspective pre-code check, three-level
   verbatim lineage, research fallbacks, and the expectation-and-resolution
   self-correction loop.
2. [architecture-and-modularity.md](architecture-and-modularity.md) — Software
   architecture practices: top-down decomposition, single-owner state, explicit
   time and fixture isolation, module entrypoints, file role headers, line
   budgets, and layered CSS ownership.
3. [delivery-and-verification.md](delivery-and-verification.md) — Stage-matched
   rigor (`prototype`, `usable`, `stable`), real-path verification, review mode
   profiles (`interactive`, or `unattended` runs that stop and wait for the owner
   after repeated failures), and
   change-based `/grill` triggers.
4. [frontend-and-visual-discipline.md](frontend-and-visual-discipline.md) —
   Separates context-driven frontend design (`docs/design/DESIGN.md` + per-view
   surface specs derived from continuous user actions, data relationships, and
   target devices under an explicit owner approval gate) from the mandatory
   frontend engineering baseline (WCAG 2.2 AA, URL-synced state, race-safe async
   and form safeguards, accessible component primitives, resilient CSS, and Core
   Web Vitals).
5. [information-organization.md](information-organization.md) — How to
   organize information for readers across documents, interface information
   architecture, and knowledge content: reader task first, organizing schemes,
   layering with context, form chosen from the question, document types by
   reader need, and coverage/scope/freshness for knowledge content.
6. [adoption-and-synchronization.md](adoption-and-synchronization.md) — External
   agent learning (`read before judgment`), safe onboarding for empty or
   large repositories, and incremental `discipline_version` upgrades.
