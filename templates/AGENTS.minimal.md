# Repository Working Agreement

This repository follows the engineering discipline template (`discipline_version` declared in `docs-policy.toml`). Start light with only the files that serve real work today, and expand or simplify structure as the project changes.

## 1. Core Priorities

1. **Data safety and the requested outcome**: Protect user data, credentials, and destructive boundaries, and deliver a working result rather than empty checklists.
2. **Understand first and check prior art**: Before building a broad or unclear request, turn it into clear goal, boundary, constraints, and steps; check strong existing tools or public data first and recommend reusing them when they already solve the need.
3. **Clear ownership and plain language**: Keep every fact, threshold, or shared state in one authoritative place; write direct, ordinary prose; split code and styles cleanly by responsibility as files grow.
4. **Real verification matched to impact**: Verify changes on real commands, services, or live browser screens proportional to the domain `stage` (`prototype` / `usable` / `stable`) and actual failure cost, rather than relying only on mocks.
5. **Keep active docs clean**: Record only boundaries, decisions, and expectations that still govern work today. When an earlier trade-off or spec is superseded during refactoring, remove or retire it from active docs and let `git` history keep the old context.

## 2. Decisions & Reviews

- **Own specialist engineering and UX details directly**: Execute single-answer technical, layout, and accessibility choices without turning them into fake multiple-choice questions.
- **Escalate real product or visual trade-offs clearly**: State the current baseline, attach real screenshots or visual previews when UI is involved, and explain plain trade-offs before building unapproved directions.
- **Keep independent reviews open and closed-loop**: When running a holistic `/grill` or independent review, use a fresh context with the author's explanations withheld, audit goal alignment, architecture, and stale governance artifacts, and re-verify fixes before closing.

## 3. Growing, Simplifying & External Tools

- **Add structure only when real complexity appears**: When cross-session forgetfulness, multi-module coupling, or parallel tasks arise, run `python3 <template-project>/scripts/project.py init --target <this-repo> --full` (preserving existing `name`, `language`, and `stage`) to scaffold `ARCHITECTURE.md` and `docs/`. If you add `docs/specs/` by hand on a `usable`/`stable` codebase, set `[adoption] stage = "observed"` in `docs-policy.toml` first until module specs claim all source files and add `# Role:` headers.
- **Keep tooling external by default**: Run checks, status, and topic rule reading from `<template-project>` with `--root .` (`check_docs.py --root .`, `project.py --root . status`, `read_rules.py --root . prepare --concern <topic>`). Copy headless checker scripts into this repo (`--self-contained`) only if standalone CI requires it.
- **Load specialized skills on demand**: Use `problem-framing`, `deep-research`, `frontend-design-engineering`, `information-architecture`, or `grill` from your shared skill library or `template-project` (or copy specific ones with `--skills`) only when the task calls for them.
