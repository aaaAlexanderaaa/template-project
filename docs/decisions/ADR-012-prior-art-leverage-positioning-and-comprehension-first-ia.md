---
id: ADR-012
kind: decision
status: current
title: "Add problem-framing skill, prior-art product surveys, differentiation without weak spots, leverage gates, and comprehension-first information architecture"
sources:
  - SRC-046
  - SRC-047
affects:
  - discipline.entry-and-contracts
  - discipline.guides-and-skills
  - discipline.templates
  - perspective.server
supersedes: []
---

# ADR-012: Prior-Art Product Surveys, Leverage Gates & Comprehension-First Information Architecture

- **Context & problem**:
  1. Field testing `information-architecture` (`ADR-011`) in both an adopting
     knowledge project and a blank standalone project revealed a deeper missing
     layer across `template-project` itself (`SRC-046`): existing pre-code
     checks looked almost exclusively inward (settled quotes, design maturity,
     domain stage, module boundaries), with zero explicit check for **prior
     art, market/product benchmarking, differentiation without weak spots, or
     leverage**.
  2. As a result, agents repeatedly invented weaker, hand-maintained copies of
     things already solved better elsewhere instead of checking existing
     solutions first, studying real open-source/commercial/mainstream/niche
     products to reverse-engineer user needs and positioning, syncing public
     data, or recommending an existing product directly when it already solves
     the need 100%.
  3. Inside `.agents/skills/information-architecture/SKILL.md`, titling and
     opening around "Exploded-View Design" nudged agents into drawing
     flowcharts and unrelated standalone charts even when a plain annotated
     essay or a synced comparison table was far easier to understand, and gave
     standalone empty projects no guard against skipping research or polishing
     layouts on sparse content.
  4. The template also lacked an explicit requirement-translation stage before
     design or coding (`SRC-047`): turning broad, vague, or negative requests
     into clear **goal, boundary, constraints, direction, and a phased plan**,
     dealing with owners who do not yet know what they want or say "I want all
     of them", and countering LLMs' bias toward premature convergence and
     endless blind local tweaks on negative feedback.

- **Chosen approach**:
  1. **Add outward-looking prior-art, differentiation, leverage, and
     requirement-translation gates at the top level (all projects)**:
     - Update the pre-code judgment in `AGENTS.md`, `templates/AGENTS.md`,
       `templates/AGENTS.zh.md`, and
       `docs/contracts/collaboration-and-governance.md`: translate vague or
       negative requests into goal, boundary, constraints, direction, and a
       phased plan first (referencing `.agents/skills/problem-framing/SKILL.md`
       for greenfield or open-ended ideas); Collaborator checks whether the need
       is already solved outside and surveys diverse real products (open-source,
       commercial, mainstream, niche) before inventing from scratch
       (recommending direct adoption when an existing tool already solves it
       well); Senior Architect focuses effort on high-leverage differentiation
       and reuses external tools/public data/authorities while avoiding obvious
       weak spots in supporting areas.
     - Update Pillar 1 in `docs/contracts/architecture-and-modularity.md` and
       Section 1 of `templates/ARCHITECTURE.md` / `templates/ARCHITECTURE.zh.md`
       to record differentiation, reused external leverage, and explicit
       non-goals directly beside system purpose.
     - Add a dedicated prior-art, leverage, and reinvention check to
       `docs/guides/grill.md` and `.agents/skills/grill/SKILL.md`.
  2. **Package portable `.agents/skills/problem-framing/SKILL.md` (transferred
     via `init` / `--sync`)**:
     - Translate loose requests into four concrete answers (Goal, Boundary,
       Constraints, Direction) plus a three-bucket plan (do now / genuine owner
       decisions / parked for later), starting from outside prior art.
     - Handle unclear or negative requirements via **experience-guided
       coarse-to-fine exploration** sized to the problem's complexity (sample
       contrasting directions from proven industry experience across realistic
       scenarios -> fast good/bad judgment -> state a stronger generalizing
       summary aloud -> zoom into the surviving region until clear direction
       settles, without arbitrary fixed sample or round counts).
     - Handle "I want all of them" by separating **sequencing** (highest-
       leverage Phase 1 loop now + external tools meanwhile + cleanly parked
       later phases) from **real UX/architecture conflicts** (state the clash
       and choose the default primary experience, backed by concrete upkeep
       cost).
  3. **Keep `information-architecture/SKILL.md` slim and non-overlapping**:
     - Trim duplicated market-survey playbooks into a short prerequisite gate
       pointing to `problem-framing` when direction is still unsettled, remove
       arbitrary count limits, put **Comprehension First** and **One Shared
       Model Across All Views** ahead of exploded-view patterns, and keep every
       entry point (`AGENTS.md`, `templates/AGENTS*.md`,
       `collaboration-and-governance.md`) concise without repeating full skill
       workflows.
  4. Record the observed violation under `ADR-011`, sync `problem-framing` in
     `scripts/projectlib/init_repo.py`, register `ADR-012` in
     `scripts/projectlib/checkout_sanitizer.py`, update `README*.md`,
     `docs/guides/onboarding.md`, `docs/specs/discipline/guides-and-skills.md`,
     `docs/contracts/adoption-and-synchronization.md`, `docs/work.toml`, and
     `tests/test_discipline_transfer_and_consistency.py`, and bump
     `discipline_version` in `docs-policy.toml` to `2026.11.8`.

- **Trade-offs & rejected alternatives**:
  - Adding a separate fourth pre-code role or a brand-new standalone
    "product-strategy" contract file was rejected: embedding the outward
    prior-art and leverage checks directly into the existing Collaborator /
    Senior Architect perspectives, `ARCHITECTURE.md` Section 1, and `/grill`
    keeps default context lean while guaranteeing every session encounters them.
  - Keeping prior-art and leverage rules only in `AGENTS.md` and omitting them
    from `information-architecture/SKILL.md` was rejected: real field testing in
    an empty repo showed the skill must remain self-contained when used without
    the rest of the template.

- **Expectation**:
  1. On a new product, domain, or major view, agents translate vague requests
     into clear goal, boundary, constraints, direction, and a phased plan, check
     existing solutions and survey real open-source/commercial/mainstream/niche
     products before designing, recommend existing tools directly when they
     already solve the need, reuse public data/authorities instead of
     hand-maintaining weak copies, and choose plain annotated essays over forced
     flowcharts whenever prose is clearer.
  2. When facing uncertain or negative feedback ("doesn't feel right") or "I
     want all of them", agents run bounded experience-guided exploration with
     explicit generalizing summaries and separate sequencing from true conflicts
     instead of blind one-off tweaks or dumping open questions back on the owner.
  3. Both full `template-project` repos and standalone blank repos loading only
     `problem-framing` or `information-architecture` exhibit this behavior
     without increasing default rule bureaucracy.
  *Wrong if* agents still guess specs on vague requests, make aimless one-off
  tweaks on negative feedback, invent weaker manual copies of existing public
  data or tools without checking outside first, visualize explanations by reflex
  when plain prose is clearer, or assemble disconnected multi-chart pages.
