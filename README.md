# Engineering Discipline Template (`template-project`)

> **中文说明**：请查看 [README_CN.md](README_CN.md)。

`template-project` is an **Engineering Discipline Template** (`discipline_version` in [docs-policy.toml](docs-policy.toml)) for software repositories built with AI coding agents. Its core product is a transferable set of engineering agreements, architectural contracts, starter templates, on-demand skills, and independent review protocols that keep codebases readable, modular, honest, and aligned with the project owner's real intent.

The Python scripts in `scripts/` and the optional local web overview (`project.py serve`) are **supporting tools** that validate single-source links and module boundaries, remind on file size budgets, and bootstrap or upgrade adopting repositories.

## What This Template Gives Any Repository

1. **Clear Entry & Priority Rules ([AGENTS.md](AGENTS.md))**: Defines rule priority, three-perspective pre-code judgment, concrete triggers by object type, and direct prohibitions against corner-cutting.
2. **Modular Contracts & Plain Language ([docs/contracts/](docs/contracts/README.md))**: Enforces single-source state ownership, five-part system architecture, stage-matched verification, active-workspace hygiene (retiring superseded trade-offs to `git` history), and plain direct prose ([docs/README.md](docs/README.md#language-standard)).
3. **Traceable Governance & Visual Direction Gate ([docs/sources.toml](docs/sources.toml), [docs/work.toml](docs/work.toml))**: Connects verbatim owner requirements (`SRC-*`), architectural decisions (`ADR-*`), design drafts (`docs/design/`), module specs (`docs/specs/`), and work items (`T-*`). Genuine product and visual direction trade-offs require rendered previews/screenshots and explicit owner approval, while specialist engineering and UX craft are executed directly by the agent.
4. **Reader-First Information & Coupled Frontend Design/Engineering ([information-organization.md](docs/contracts/information-organization.md), [frontend-and-visual-discipline.md](docs/contracts/frontend-and-visual-discipline.md))**: Organizes docs, screens, and knowledge content around the reader's task, and pairs context-driven frontend design (`docs/design/DESIGN.md` + surface specs) with mandatory frontend engineering baselines (WCAG 2.2 AA, URL-synced state, accessible primitives, form/async safeguards, zero hover shift, and live browser audits).
5. **Open-Ended, Closed-Loop Independent Review ([docs/guides/grill.md](docs/guides/grill.md), [templates/independent-review.md](templates/independent-review.md))**: Uses fresh reviewer contexts with author explanations withheld, open holistic inspection across architecture and active-workspace hygiene, expectation-first coverage and dated-source currency checks, and closed-loop re-verification back to original reviewers.
6. **Proportional Onboarding That Grows and Simplifies Cleanly ([docs/guides/onboarding.md](docs/guides/onboarding.md), [templates/](templates/README.md))**: Starts minimal with external `--root` tools by default, expands to multi-module docs (`--full`) or headless standalone CI scripts (`--self-contained`) only when needed, and simplifies cleanly after refactoring without leaking template internals.

## Current State & Pending Owner Decisions

Task state lives only in [docs/work.toml](docs/work.toml). Run `python3 scripts/project.py status` to see blocked owner decisions, tasks ready for owner sign-off, domain progress, and review accumulation; `python3 scripts/project.py serve` shows the same data in a local web overview.

## Quick Start & Adoption Modes

| Command mode | What gets written into the target repo | When to use |
|---|---|---|
| **Default (`init`)** | Only `AGENTS.md` (minimal), minimal `docs-policy.toml`, and a short `README.md` in empty dirs | Small tools, single-module apps, new prototypes; run checks externally with `--root` |
| **`--full`** | Adds `ARCHITECTURE.md`, `docs/README.md`, `docs/sources.toml`, `docs/work.toml`, `architecture-rules.toml` (preserves existing name/lang/stage) | Growing or existing multi-module projects needing cross-session memory and boundary specs |
| **`--self-contained`** | Copies headless checker `scripts/` (no local `web/` UI), `docs/contracts/`, `docs/guides/`, matching `templates/` & skills | Repositories that must run checks in standalone CI without a sibling `template-project` |
| **`--with-web` / `--skills`** | `--with-web` adds `scripts/projectlib/web/` to `--self-contained`; `--skills a,b` copies specific full skill folders without vendoring scripts | Offline local web serving or picking individual skills on demand |

```bash
# 1. Start a new project (minimal + external --root tools by default):
python3 scripts/project.py init --target /path/to/new-repo --name "My Product" --lang en
python3 scripts/project.py init --target /path/to/new-repo --name "我的项目" --lang zh

# 2. Check status, validate, or prepare topic rules without copying scripts into the target repo:
python3 scripts/check_docs.py --root /path/to/new-repo
python3 scripts/project.py --root /path/to/new-repo status
python3 scripts/read_rules.py --root /path/to/new-repo prepare --concern architecture

# 3. Expand later when real coupling appears, or upgrade an adopting repo (sync refreshes only copies already present):
python3 scripts/project.py init --target /path/to/new-repo --full
python3 scripts/read_rules.py onboard --target /path/to/existing-repo
python3 scripts/project.py init --target /path/to/existing-repo --sync
```

To simplify a refactored project back down, remove obsolete `docs/specs/`, `[adoption]`, or vendored `scripts/` directly; external `--root` checks and `--sync` adapt automatically without re-injecting deleted files.

### Verify this repository cleanly

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
python3 scripts/check_docs.py --strict
python3 scripts/project.py status
```

## Key Entrypoints & On-Demand Skills

| File | Role |
|---|---|
| [AGENTS.md](AGENTS.md) | Top-level working agreement loaded by every human and AI session |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Positioning, core operational loop, constraints, state ownership, subsystems, and transfer paths |
| [docs-policy.toml](docs-policy.toml) | `discipline_version`, line budgets, and review cadence |
| [docs/README.md](docs/README.md) | Document map, plain-language rules, and context-reading workflow |
| [docs/contracts/README.md](docs/contracts/README.md) | Index of normative engineering contracts (one topic per file) |
| [docs/guides/onboarding.md](docs/guides/onboarding.md) | Step-by-step onboarding, expansion, simplification, and `--sync` playbook |
| [docs/guides/release-notes.md](docs/guides/release-notes.md) | Version-by-version upgrade notes for adopting repositories |
| [templates/README.md](templates/README.md) | Minimal and full starter templates for adopting repositories |
| [.agents/skills/problem-framing/SKILL.md](.agents/skills/problem-framing/SKILL.md) | On-demand skill (copied via `--self-contained` or `--skills`): turns broad, vague, or negative requests into clear goal, boundary, constraints, direction, and phased plans using prior-art surveys and bounded exploration |
| [.agents/skills/deep-research/SKILL.md](.agents/skills/deep-research/SKILL.md) | On-demand skill (`--self-contained` / `--skills`): primary-source research and reusable source discovery (reuse verified sources first, multi-line discovery, official-API fallbacks, primary-source settlement) |
| [.agents/skills/frontend-design-engineering/SKILL.md](.agents/skills/frontend-design-engineering/SKILL.md) | On-demand skill (`--self-contained` on UI repos / `--skills`): pairs domain-driven UI design derivation (`DESIGN.md` + surface specs) with frontend engineering baselines and live browser audits |
| [.agents/skills/information-architecture/SKILL.md](.agents/skills/information-architecture/SKILL.md) | On-demand skill (`--self-contained` / `--skills`): structures complex knowledge bases and multi-angle data views around outside prior art, comprehension first, and one shared model |
| [.agents/skills/clean-chatgpt-flavor/SKILL.md](.agents/skills/clean-chatgpt-flavor/SKILL.md) | Standalone add-on skill (also at [clean-chatgpt-flavor](https://github.com/aaaAlexanderaaa/clean-chatgpt-flavor)): cleans defensive disclaimers in prose and inventories unnecessary SHA-256 or defensive code before refactoring |
| [.agents/skills/plain-chinese-writing/SKILL.md](.agents/skills/plain-chinese-writing/SKILL.md) | Standalone add-on skill: writes and edits natural modern Chinese prose using positive craft standards rather than negative word lists |
