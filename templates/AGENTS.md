# Repository Working Agreement

This repository follows the engineering discipline template (`discipline_version`
declared in `docs-policy.toml`). Keep plain language, single-source truth,
explicit module boundaries, real verification, and owner decision authority
intact as the codebase grows.

## 1. Priority Order

1. **Data safety and the requested outcome**: Protect user data, credentials,
   and destructive boundaries, and deliver working results rather than empty
   checklists; never let local checklists, side fixes, or mechanical subtraction
   replace the stated goal.
2. **Shared vocabulary and single source of truth**: Give every concept one
   name and every state value, config threshold, or promise one authoritative
   file.
3. **Clear boundaries, plain language, and isolated styles**: Write direct prose
   in the project's chosen language, put a `# Role:` header in every source and style file claimed by a spec's `owns`, keep
   modules decoupled, and separate style tokens from component styles.
4. **Stage- and mode-matched verification**: Run real end-to-end checks scaled to
   the target domain `stage` (`prototype` 0->0.1, `usable` 0.1->1, `stable` 1->N)
   and `[collaboration]` mode (`interactive` vs `unattended` bounded by `charter.md`).
5. **Lineage sync & active-doc hygiene**: Keep `docs/sources.toml`, `docs/decisions/`, `docs/design/`,
   `docs/specs/`, and `docs/work.toml` synchronized when scope or design changes, and clear superseded early trade-offs or obsolete specs out of active paths (leaving full history to `git`).

## 2. Three-Perspective Check & Proactive Engineering Before Coding

1. **Executor**: Separate settled requirements (`docs/sources.toml`, current
   specs) from open product choices. Follow settled facts; challenge an
   assumption only with concrete evidence.
2. **Collaborator**: Check outside prior art first (survey diverse real
   products and recommend using an existing tool directly if it already solves
   the need well), and match structure to design stability.
3. **Senior Architect**: Inspect domain `stage` (`docs/specs/<domain>/README.md`,
   default in `docs-policy.toml`) and **leverage**: focus on real
   differentiation, reuse external tools/public data/authorities instead of
   maintaining weaker copies, keep supporting parts free of weak spots, and
   proactively write clear runtime boundaries when given an informal brief.

## 3. Required Triggers by Object or Effect

> When `scripts/`, `docs/contracts/`, or `.agents/skills/` stay external (default unless initialized with `--self-contained`), run `<template-project>/scripts/read_rules.py --root . prepare --concern <topic>` (which reads missing shared contracts from `template-project` automatically) and load shared skills from your local skill library or `template-project`.

| Object or situation | Required action |
|---|---|
| Broad, vague, or negative request ("build X", "feels wrong", or "want all") | Translate into goal, boundary, constraints, direction, and a phased plan first (load `problem-framing/SKILL.md` for open-ended ideas); check prior art and separate sequencing from conflicts (`read_rules.py prepare --concern governance`). |
| Unfamiliar domain investigation, knowledge population, or contested facts | Load `deep-research/SKILL.md` (and `research-and-access.md`); reuse verified sources first, use official public APIs on JS shells or `403`s without bypassing controls, and settle claims on primary records. |
| Human- or AI-readable text (`README.md`, `ARCHITECTURE.md`, specs, CLI, errors, UI) | State plainly what the object is, how it works, and what problem it solves; avoid coined jargon, conflicting numbering, and stacked disclaimers (`docs/README.md#language-standard`). |
| Architecture or module description | Cover positioning/non-goals, runtime flow (`mermaid`), bounded interfaces and forbidden couplings, single-owner state/constraints, and checks (`read_rules.py prepare --concern architecture`). |
| Shared value across memory, DB, API, DOM, URL, or config | Assign one authoritative owner and compute derived views mechanically (`read_rules.py prepare --concern state`). |
| Product direction, interaction flow, or UI layout (`docs/design/`) | Read `read_rules.py prepare --concern frontend` (load `frontend-design-engineering/SKILL.md` for new UI derivation or audits). Escalate only real visual/product trade-offs with rendered screenshots (`blocked` until approval); own specialist UX and WCAG 2.2 AA / URL-state engineering baselines directly. |
| Organizing docs, screens, or knowledge content for readers | Read `read_rules.py prepare --concern information` (load `information-architecture/SKILL.md` for complex knowledge networks or multi-angle data views). Start from the reader's task and put the answer first. |
| Source files and CSS growth | Read `read_rules.py prepare --concern architecture` (add `--concern css` for styles). Put a `# Role:` header on every file claimed by a spec's `owns`, and split by responsibility when past `docs-policy.toml` reminders. |
| Substantive owner quote, trade-off, or direction change | Read `read_rules.py prepare --concern governance --concern lineage`. Own specialist engineering details directly; record substantive owner quotes verbatim in `docs/sources.toml` and attach cross-module quotes only to their ADR's `sources` with `affects`. |
| Task execution, review cadence, or unattended mode | Read `read_rules.py prepare --concern verification`. Verify changes on real execution paths scaled to `stage` and `[collaboration]` mode (`unattended` stays inside `charter.md`); the owner decides when to run `/grill`. |
| Independent review or verification | Load `grill/SKILL.md` and read `read_rules.py prepare --concern review`. Reviewers work in a fresh context without author explanations and report findings; the owner decides status. |
| Discipline onboarding or version sync | Read `read_rules.py prepare --concern onboarding`. Upgrade with `python3 <template>/scripts/project.py init --target . --sync`, then apply newer entries in `docs/guides/release-notes.md` (local copy or in `<template>`). Project-owned files stay intact. |

## 4. Direct Prohibitions Against Corner-Cutting

- **Run real execution paths and behavior checks**: Verify working CLIs,
  servers, or UI states rather than trusting mocked checks alone.
- **Keep independent review open, free of the author's explanations, and closed-loop**: Start
  with an open whole-system mandate, withhold author explanations until first
  findings land, inspect architecture and consistency before code details, and
  re-verify fixes with the original reviewer (plus a fresh context on large
  structural changes) before closing.
- **Never treat unapproved drafts as owner sign-off, or push specialist details as fake choices**: Block pending product/visual direction trade-offs in `docs/work.toml` (with rendered visual previews/screenshots) until the owner chooses explicitly, while executing single-answer specialist UX/accessibility/layout fixes directly and inspecting real screenshots.
- **Finish authorized tasks cleanly**: Complete implementation and checks
  end-to-end unless blocked on a real product decision.

## 5. Single-Source Commands & Identity Guard

When `scripts/` stays external (default), run the same commands via `<template-project>/scripts/<tool>.py --root . ...`:

- Inspect file/module context before editing: `python3 scripts/project.py context <path-or-id>`
- Inspect roadmap, directory layout, and blockers: `python3 scripts/project.py status` (`python3 scripts/project.py serve` shows the same information as a local web page)
- Prepare topic rules (with automatic template fallback when contracts stay external): `python3 scripts/read_rules.py prepare --concern <topic>`
- Ensure `docs-policy.toml` sets `identity = "product"` rather than copying `template` settings unchanged.
- Verify tests and structural rules:

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
python3 scripts/check_docs.py   # add --strict in CI once stable; reminders never fail the build
```
