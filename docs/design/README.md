# Frontend Design System & Surface Specifications

Project-wide UI design systems (`docs/design/DESIGN.md`, started from `templates/design-system.md`) and per-view surface specs (`kind: surface-spec`, started from `templates/surface-spec.md`) live in this directory. Together they connect context-driven frontend design choices (audience, continuous actions, device ergonomics, visual hierarchy, semantic tokens) with frontend engineering execution:

- [DESIGN.md](DESIGN.md) — **Approved design system** (`SRC-038`, `SRC-040` / `ADR-010`) owning semantic tokens, typographic scale, responsive master-detail interaction model, URL state rules, and proportional encodings for this repository's local web overview.
- [perspective-web.md](perspective-web.md) — **Approved surface spec** (`T-212`) for the 4-view local web overview in `scripts/projectlib/web/`. Earlier superseded Option A/B/C comparison HTML stays in `git` history rather than active paths. Implementation task state lives in `docs/work.toml`.
