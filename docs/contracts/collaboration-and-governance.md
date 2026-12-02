---
doc_type: contract
status: current
authority: normative
---

# Collaboration, Governance & Bidirectional Lineage

<!-- required-reading: governance-boundary -->
## Decision Authority Boundary

Product direction, audience priority, aesthetic direction, scope vs. cost
trade-offs, irreversible external side effects, and risk acceptance belong to
the human owner. Technical architecture, specialist UX/information-architecture
craft, reversible implementation choices, and factual investigation belong to
the engineering agent:

- **Investigate before asking**: Resolve checkable technical facts from code,
  Git history, local tests, and primary documentation before asking the owner.
- **Own specialist judgments directly (never ask fake multiple-choice questions)**:
  When a technical or UX/interaction question has one clearly superior
  professional answer—such as putting system purpose ahead of routine admin rows,
  preventing list jumps during inspection, adding proportional visuals, or
  setting responsive breakpoints—execute it directly. Never invent inferior
  strawman options to make a non-specialist owner rubber-stamp engineering or
  detailed design craft.
- **Show baseline context and real visuals before asking genuine trade-offs**:
  Escalate to the owner (`blocked` in `work.toml` when asynchronous) only when
  viable options trade off real product outcomes (who the product prioritizes,
  what capability is gained vs. given up, overall visual feel, or security/data
  risk). Never assume the owner remembers internal code or has opened the
  current screen: state what exists today and why it falls short in plain words,
  attach rendered screenshots or visual previews whenever UI or layout is
  involved (never ask an owner to picture layouts from prose), and frame choices
  around plain trade-offs free of internal field names or pixel thresholds.
- **Separate primary goals from side fixes in owner choices**: When presenting
  options, keep the owner's requested goal separate from opportunistic script
  fixes or legacy cleanup instead of bundling both into one recommended option,
  and state the real change footprint plainly.
<!-- /required-reading: governance-boundary -->

<!-- required-reading: three-perspectives -->
## Three-Perspective Pre-Code Judgment

When a request arrives broad, vague, or mainly negative ("this feels wrong"), translate it into a clear **goal, boundary, constraints, direction, and phased plan** before designing or coding (loading `.agents/skills/problem-framing/SKILL.md` for open-ended ideas). For uncertain or negative feedback, explore contrasting experience-backed directions sized to the problem and summarize choices aloud into a stronger rule instead of making blind one-off tweaks; when the owner says "I want all of them", separate sequencing from real UX/architecture conflicts.

Replace rigid pre-code forms with three simultaneous questions before touching
implementation:

1. **Executor**: Which constraints are already settled by the owner (`SRC-*`
   and current `ADR-*`), and which choices remain open? Follow settled choices;
   propose an alternative only when concrete evidence shows a substantially
   better result.
2. **Collaborator**: Check outside prior art before inventing, and judge how
   close the request is to a stable design. Most needs already have solutions
   or workarounds elsewhere: before shaping a new product, domain, or major
   feature, survey strong open-source, commercial, mainstream, and niche
   products to see how they define user needs and positioning—recommending
   direct adoption when one already solves the need well. Keep early slices
   light, then write clear boundaries into module specs once direction settles.
3. **Senior Architect**: What `stage` (`prototype`, `usable`, `stable`) governs
   this domain, what engineering property decides success right now, and
   **where is the highest leverage**? Concentrate effort on real
   differentiation; reuse proven tools, public datasets, or authoritative
   sources instead of hand-maintaining weaker wheels while keeping supporting
   parts free of obvious weak spots.
<!-- /required-reading: three-perspectives -->

<!-- required-reading: three-level-bidirectional-lineage -->
## Three-Level Bidirectional Lineage

Preserve intent across sessions and design pivots without duplicating prose:

- **1. Verbatim User Quotes (`docs/sources.toml`)**: Record only owner quotes
  that **substantively shape or redirect project direction, boundaries, or
  design choices** (not routine chat or minor wording tweaks). Order entries
  chronologically (earliest first) and store the owner's exact unedited words
  in their original language (`quote = '''...'''`) with `id = "SRC-NNN"`,
  `date`, `status = "active" | "deferred" | "retired"`, and brief `context`.
  Never translate, condense, or paraphrase `quote` into processed summaries.
  Option text proposed by the agent and selected by the owner counts in `quote`
  only when it resolves a genuine product or directional trade-off framed with
  clear baseline context (with `context` stating which part the agent wrote);
  never record default clicks on specialist UX/engineering details as owner
  mandates, and mark any ungrounded entry `status = "retired"`. Preset options picked in
  the web overview stay on the task as `selected_option`.
- **2. Architectural & Module Specs (`docs/specs/**/*.md` & `docs/decisions/ADR-*.md`)**:
  Record how requirements and technical constraints translate into boundaries
  and trade-offs. Link upstream `sources: [SRC-...]` and, when overturning an
  earlier choice, link `supersedes: [ADR-...]` so future sessions can see *why*
  the old approach was abandoned. A module spec's `sources` list only quotes
  about that module. A quote behind a cross-module decision is recorded once in
  the ADR's `sources` with `affects`; `project.py context` shows it on each
  affected module as a one-line reference and `project.py trace` shows the full
  text. `check_docs.py` reports a spec that re-lists a quote an ADR already
  brings. Purely technical decisions state
  their technical rationale directly without inventing forced links to user quotes.
- **3. Implementation & Work Queue (`owns` globs & `docs/work.toml`)**: Module
  specs claim concrete source paths via `owns`, and `work.toml` links tasks and
  milestones to module/ADR/source IDs.

Both directions stay mechanically queryable via `python3 scripts/project.py trace <id>`:
- **Downstream (`Quotes → Specs → Tasks & Code`)**: Check which specs, modules,
  and tasks fulfill a user quote—and surface active quotes that have zero
  coverage or open gaps.
- **Upstream (`Code → Specs → Quotes`)**: Starting from any source file or
  oversized module, trace why it exists, what user promise it serves, and which
  original quote anchored it.
<!-- /required-reading: three-level-bidirectional-lineage -->

<!-- required-reading: inquiry-and-fallback -->
## Research & Capability-Preserving Fallback

- Verify unfamiliar APIs, standards, and external claims against primary
  sources rather than reconstructing from memory; expand through concrete
  practitioners and check counter-arguments on contested questions (see
  [research-and-access.md](../guides/research-and-access.md)).
- When a tool or integration is unavailable (for example, an offline bridge or
  sandbox restriction), switch to a capability-preserving fallback with
  comparable evidence quality or report the exact remaining boundary plainly.
<!-- /required-reading: inquiry-and-fallback -->

<!-- required-reading: expectations-and-resolutions -->
## Judgments, Expectations & Three Resolutions

A model remembers nothing between sessions; it knows what the project documents
tell it. So the discipline corrects itself through its documents:

- **A judgment states its expectation**: what should happen because of it, and
  what would show it is wrong. Judgments are ADRs, module `promise`s, checks
  that can fail the build, and the project's health constraints.
- **An expectation violation is recorded under the judgment it contradicts**,
  when it is seen, and ends in one of three resolutions:
  - **Revise the expectation**: the expectation was wrong; change or retire the
    judgment. This is how rules are removed.
  - **Correct the phenomenon**: the expectation is right; fix the code or
    documents.
  - **Accept with a stronger description**: the old expectation described part
    of the picture; write one description that covers both and can still be
    contradicted. An exception attached to the old text does not count.
    Accepting a minor violation is recorded the same way, so later sessions do
    not argue it again.
- **The project's goal and the owner quotes decide which resolution applies**;
  who decides follows the authority boundary above.
- **Health constraints live in `ARCHITECTURE.md`, next to the goal they
  serve**. The project chooses a few and adjusts them sparingly against the
  goal.
- **Numbers remind; only facts fail the build.** A check fails the build only
  when a script can decide right or wrong. A number that stands in for a
  judgment (a line count meaning "too big") only reminds.
- **Active workspace hygiene vs. `git` history**: Active documents (`AGENTS.md`,
  `ARCHITECTURE.md`, `docs/sources.toml`, `docs/decisions/`, `docs/specs/`,
  `docs/work.toml`) keep only boundaries, decisions, quotes, and expectations
  that **still govern the repository today**. When an earlier trade-off, quote,
  or spec is superseded by a later architecture change or simplification, retire
  or remove it from active context (recording `status = "retired"` / `status:
  superseded` or removing dead rules) and let `git` history preserve the full
  historical text so obsolete trade-offs do not clutter daily sessions.
- **In a holistic review**, judgments with open violations come first, and
  removing something is the first option considered—including retiring superseded
  early trade-offs and pruning governance files that no longer match the
  project's real complexity. Subtraction means
  rethinking how to achieve the goal cleanly without piling up debt, never
  abandoning the goal; before reworking a side task or review finding, verify
  that it still serves the main goal or drop it.
<!-- /required-reading: expectations-and-resolutions -->
