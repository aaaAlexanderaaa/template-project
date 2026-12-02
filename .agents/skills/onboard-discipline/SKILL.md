---
name: onboard-discipline
description: Inventory a new or existing repository, compare its facts against template-project contracts, and adopt or upgrade single-source-of-truth engineering discipline safely.
---

# Onboard Discipline Skill

1. Run `python3 scripts/read_rules.py onboard --target <target-path>` to inspect
   existing instructions, Git state, directory layout, LOC, UI/CSS files,
   oversized files, vendored scripts, and `discipline_version`.
2. Read the required contracts listed by `onboard` (always `AGENTS.md`,
   `docs/README.md`, [adoption-and-synchronization.md](../../../docs/contracts/adoption-and-synchronization.md),
   and [onboarding.md](../../../docs/guides/onboarding.md), plus any domain
   contract triggered by the target repository's real complexity or files).
3. Classify applicable practices against concrete target facts (*covered*,
   *adopt*, or *not applicable with concrete fact*), and choose the matching
   footprint:
   - Default minimal start (`project.py init`: minimal `AGENTS.md` +
     `docs-policy.toml`, keeping `scripts/` external via `--root`);
   - Multi-module docs (`--full`, starting at `stage = "observed"` on existing
     codebases);
   - Standalone CI vendoring (`--self-contained`, plus `--skills` if needed); or
   - Incremental sync (`--sync`, respecting external vs. vendored scripts and
     applying [release-notes.md](../../../docs/guides/release-notes.md)).
4. Persist settled applicability decisions to disk in the target repository
   (asking first before vendoring scripts, enabling blocking CI gates, or
   editing product code).
