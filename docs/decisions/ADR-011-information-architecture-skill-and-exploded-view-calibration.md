---
id: ADR-011
kind: decision
status: current
title: "Package a portable, plain-language information-architecture skill for exploded-view complex knowledge and data systems alongside minimal contract baselines"
sources:
  - SRC-045
affects:
  - discipline.entry-and-contracts
  - discipline.guides-and-skills
  - discipline.templates
  - perspective.server
supersedes: []
---

# ADR-011: Portable `information-architecture` Skill & Exploded-View Calibration

- **Context & problem**:
  1. Real-world use in an adopting knowledge repository under `2026.11.6` showed
     that static baseline rules in `docs/contracts/information-organization.md`
     still allowed agents to produce flat card grids, jargon-packed summaries,
     invented internal numbering, developer meta-notes on reader pages, unused
     or duplicated visual channels, and disconnected page jumps when drilling
     into complex domains (`SRC-045`).
  2. Adding more abstract principles to default contracts would increase context
     weight without giving an unprimed agent a practical sense of what a good
     result looks like—leaving it prone to three failure modes: aiming too
     shallow (flat lists and card walls), aiming too far (unreadable 3D clouds
     or custom engines that waste tokens and hurt comprehension), or matching
     the wrong presentation to the material (for example forcing a statistical
     particle view onto a conceptual learning system).
  3. From a systems-engineering perspective (Herbert Simon's near-decomposable
     systems and division of work across specialized components), the template
     should keep baseline contracts short, delegate specialized workflows to
     distinct on-demand skills, and let each project adapt its form to its
     actual reader environment (`SRC-045`).

- **Chosen approach**:
  1. **Package `.agents/skills/information-architecture/SKILL.md` as a portable,
     self-contained on-demand skill (transferred via `init` / `--sync`)**:
     - Define the target state of an "exploded view" of complex information via
       **five observable reader capabilities** (30-second assembled overview,
       axis-aligned disassembly with preserved position, readable leaf items
       with foldable prerequisite steps and honest external-authority bounds,
       object constancy across viewing angles, and 10x local growth) without
       hardcoding personal layout preferences.
     - Anchor practical judgment with a **three-band calibration corridor**
       (`Too shallow` vs. `Balanced target` vs. `Over-engineered`) across zoom
       levels, connections, visual channels, density/steps, and engineering
       investment.
     - Provide neutral **best-practice rules**: matching main form to material
       type (uniform empirical records vs. heterogeneous concept networks vs.
       rule/doc sets), orthogonal visual variable pairing (Bertin/Munzner),
       4-tier discrete semantic zoom, near-decomposable recursive subdivision
       with local additions and global checks, pure reader terminology, three
       public reference archetypes, real cross-section prototyping, and six
       pre-delivery probes.
     - Delegate specialized research, UI engineering/tokens, prose revision,
       and blind review cleanly to companion skills rather than duplicating
       their workflows.
  2. **Keep `docs/contracts/information-organization.md` and
     `docs/contracts/frontend-and-visual-discipline.md` lean and aligned**:
     - Keep `information-organization.md` as the everyday baseline for any doc,
       screen, or knowledge page; add only concise clarifications on pure reader
       naming, real scale/foldable steps in summary layers, local scaling, and a
       pointer to `information-architecture` for complex multi-scale systems.
     - Add one concise sentence in `frontend-and-visual-discipline.md` (and
       `frontend-design-engineering`) covering orthogonal visual channels and
       discrete semantic zoom.
  3. **Wire triggers, downstream transfer, sanitizer, and tests**:
     - Update the `information` trigger row in `AGENTS.md`,
       `templates/AGENTS.md`, and `templates/AGENTS.zh.md` to reference
       `.agents/skills/information-architecture/SKILL.md`.
     - Sync `information-architecture` in `scripts/projectlib/init_repo.py`,
       register `ADR-011` in `scripts/projectlib/checkout_sanitizer.py`, update
       specs/guides/READMEs and `adoption-and-synchronization.md`, bump
       `discipline_version` in `docs-policy.toml` to `2026.11.7`, and record the
       observed violation under `ADR-006`.

- **Trade-offs & rejected alternatives**:
  - Keeping `information-architecture` as an un-synced optional add-on was
    rejected: downstream repos would not have the file on disk and trigger rows
    in `templates/AGENTS*.md` could not point to it, recreating the original
    problem where agents forget to apply it; as an on-demand skill, syncing the
    file adds zero default context load for simple repos.
  - Turning the skill into a rigid 5-step mechanical waterfall was rejected:
    complex architecture converges through iterative cross-section prototyping
    and back-and-forth calibration rather than mechanical form-filling.
  - Hardcoding concrete visual layouts or personal aesthetic preferences inside
    the skill was rejected: preferences stay outside the template, while the
    skill remains neutral across domains.

- **Expectation**:
  1. When an unprimed agent loads `information-architecture` for a complex
     knowledge network, multi-angle data exploration, or large doc set, it
     starts from one real cross-section, chooses a form matched to the material,
     stays inside the balanced corridor (no flat equal boxes, no unreadable
     hairball/3D overkill, no internal codes on reader views), and hands off
     specialized research, frontend engineering, and prose work cleanly.
  2. Simple projects pay zero default context bloat while receiving the skill
     cleanly via `init` / `--sync` with zero leaked internal template references.
  *Wrong if* agents loading the skill still default to disconnected flat card
  grids or over-engineered unreadable visual toys, or if the skill drifts into
  prescribing one fixed layout across unrelated domains.

- **Observed violation & resolution (2026-12-01, `SRC-046`)**:
  - *Observed*: Immediate real-world tests of `information-architecture` in both
    an existing knowledge repository and a brand-new empty repository exposed
    four gaps: (1) leading with "Exploded-View Design" pulled agents toward
    visualizing by reflex (building flowcharts where an annotated essay was
    far easier to read); (2) agents still stacked unrelated standalone charts
    instead of keeping every view tied to one shared model; (3) neither the
    skill nor top-level `template-project` rules required checking outside
    prior art, surveying diverse real products (open-source, commercial,
    mainstream, niche), avoiding hand-maintained weak copies, or checking for
    leverage (including recommending an existing product directly to save 100%
    of build cost); and (4) agents polished layouts on top of sparse content
    before reaching real material depth.
  - *Resolution (Accept with stronger description — applied in `ADR-012`)*:
    Elevate prior-art checks, real-product positioning, differentiation without
    weak spots, and leverage into top-level governance, architecture templates,
    and `/grill`, and revise `.agents/skills/information-architecture/SKILL.md`
    to lead with outside prior art, leverage, comprehension-first form choice
    (prose vs. tables vs. exploded views), shared-model unity, and material
    depth checks so it works even in a brand-new standalone repository.
