# Repository Working Agreement

This repository is the engineering discipline template (current `discipline_version`
lives in `docs-policy.toml`). It gives human owners and AI coding agents clear
engineering rules, single-owner documents, and Python scripts that check code
structure and explain the whole project clearly.

## 1. Priority Order

Apply these priorities in order whenever requirements pull against each other:

1. **Data safety and the requested outcome**: Protect user data, credentials,
   and destructive boundaries, and deliver the working result the owner asked
   for rather than extra paperwork; never let local checklists, side fixes, or
   mechanical subtraction replace the stated goal.
2. **Shared vocabulary and single source of truth**: Give each concept one name
   and give every fact, state value, or threshold one authoritative owner file.
3. **Module boundaries, file role headers, and isolated styles**: Keep modules
   focused, declare each file's responsibility at the top of the file, and
   split CSS from shared tokens to component-local files.
4. **Stage- and environment-matched verification**: Run real end-to-end checks
   proportional to the domain stage (`prototype`, `usable`, `stable`) and
   collaboration mode (`interactive` vs `unattended`).
5. **Documentation and work-queue synchronization**: Update the owning spec,
   `docs/sources.toml`, or `docs/work.toml` when facts change without duplicating
   descriptions across files.

## 2. Three-Perspective Judgment Before Writing Code

Before choosing how much design or process a task needs, think from three roles
at once:

- **Executor**: Separate what the owner already decided from what remains open.
  Follow settled choices directly; challenge a constraint only when concrete
  evidence shows a clearly better alternative, and explain the trade-off plainly.
- **Collaborator**: Check outside prior art first (most needs already have
  solutions or workarounds; survey diverse real products and recommend direct
  use when one already solves the need well) and match structure to design
  stability.
- **Senior Architect**: Check domain `stage` (`prototype` 0->0.1, `usable`
  0.1->1, `stable` 1->N) and **leverage**: focus effort on real
  differentiation, reuse proven tools/public data/authorities instead of
  maintaining weaker copies, keep supporting parts free of obvious weak spots,
  and scale review rigor to stage.

## 3. Concrete Triggers (By Object and Effect)

Apply the linked rule whenever your work touches the object below:

| Concrete object or effect | Required action and rule owner |
|---|---|
| Broad, vague, or negative request ("build X", "feels wrong", or "want all") | Translate into goal, boundary, constraints, direction, and a phased plan before building (load [.agents/skills/problem-framing/SKILL.md](.agents/skills/problem-framing/SKILL.md) for open-ended ideas). Check prior art first; explore contrasting directions with generalizing summaries; separate sequencing from real conflicts. Owner: [collaboration-and-governance.md](docs/contracts/collaboration-and-governance.md#three-perspectives) |
| Investigating an unfamiliar domain, populating a knowledge base, or checking contested facts | Load [.agents/skills/deep-research/SKILL.md](.agents/skills/deep-research/SKILL.md) and [research-and-access.md](docs/guides/research-and-access.md). Reuse already verified project or workspace sources first, discover across authorities/communities/public `SKILL.md` repos/native-language friction terms, prefer official public APIs on JS shells or `403`s without bypassing controls, settle claims only on primary records, and persist reusable sources at the matching layer. |
| Any text read by humans or later AI sessions (`README.md`, `ARCHITECTURE.md`, specs, ADRs, CLI output, error messages, UI copy) | Use plain, direct language matching the project's chosen language: state what the object is, how it works, and what problem it solves; avoid coined jargon, stacked disclaimers, and raw enum tokens. Owner: [docs/README.md](docs/README.md#language-standard) |
| Any value read in more than one place (DB, API, memory, DOM, URL, or config) | Assign one authoritative owner and compute downstream copies mechanically. Owner: [architecture-and-modularity.md](docs/contracts/architecture-and-modularity.md#single-source-of-state) |
| Creating a file, adding a new responsibility, or growing code/CSS | Before adding files or growing one, read `python3 scripts/read_rules.py prepare --concern architecture` (and `--concern css` for styles). Every source and style file claimed by a spec's `owns` starts with a `# Role:` header; split files by responsibility when they grow past the line-budget reminders in `docs-policy.toml`, never by squeezing lines. Owner: [architecture-and-modularity.md](docs/contracts/architecture-and-modularity.md) |
| Architecture or module boundary description (`ARCHITECTURE.md`, domain/module specs) | Cover all five parts: positioning/non-goals, end-to-end runtime/control logic (`mermaid`), bounded interfaces & forbidden couplings, single-source state & hard invariants, and entrypoints/fitness checks. Owner: [architecture-and-modularity.md](docs/contracts/architecture-and-modularity.md#decomposition-and-ownership) |
| Product direction, interaction flow, or visual UI design (`docs/design/`, web pages) | Before any product or UI work, read `python3 scripts/read_rules.py prepare --concern frontend` (and load [.agents/skills/frontend-design-engineering/SKILL.md](.agents/skills/frontend-design-engineering/SKILL.md) when deriving a new UI or running a UI audit). Escalate only real product/visual direction trade-offs with rendered visual previews/screenshots and plain trade-offs; execute specialist UX craft and mandatory WCAG 2.2 AA / URL-state / primitive engineering baselines directly and inspect real screenshots before delivery. Owner: [frontend-and-visual-discipline.md](docs/contracts/frontend-and-visual-discipline.md) and [grill.md](docs/guides/grill.md) |
| Organizing information for readers (doc structure, navigation, screen content, knowledge or reference content) | Before structuring docs, screens, or knowledge content, read `python3 scripts/read_rules.py prepare --concern information` (and load [.agents/skills/information-architecture/SKILL.md](.agents/skills/information-architecture/SKILL.md) when structuring complex knowledge networks, multi-angle data explorations, or large information spaces). Start from the reader's task and put the answer first. Owner: [information-organization.md](docs/contracts/information-organization.md) |
| Substantive owner quote, trade-off decision, or direction change | Read `python3 scripts/read_rules.py prepare --concern governance --concern lineage`. Own specialist engineering judgments directly; when escalating a genuine direction trade-off, show current context and plain business/product trade-offs rather than fake technical multiple-choice. Record the owner's exact words in `docs/sources.toml`; a quote behind a cross-module decision goes only into that ADR's `sources` with `affects`, never copied into module specs (`check_docs.py` reports copies). Owner: [collaboration-and-governance.md](docs/contracts/collaboration-and-governance.md) |
| Authorized task execution, review cadence, or unattended loop | Read `python3 scripts/read_rules.py prepare --concern verification`. Finish implementation with real verification scaled to the domain `stage` and `[collaboration]` mode; the owner decides when to run `/grill`, and agents only remind. Owner: [delivery-and-verification.md](docs/contracts/delivery-and-verification.md) |
| Independent review or requested `/grill` check | Load [.agents/skills/grill/SKILL.md](.agents/skills/grill/SKILL.md) and read `python3 scripts/read_rules.py prepare --concern review`. Reviewers work in a fresh context without the author's explanations and report findings; the owner decides status. Owner: [delivery-and-verification.md](docs/contracts/delivery-and-verification.md#independent-review-definition) |
| External learning (`"learn from template-project"`), onboarding, or template transfer | Read `python3 scripts/read_rules.py prepare --concern onboarding`. Inventory with `python3 scripts/read_rules.py onboard --target <path>`, start light by default with `python3 scripts/project.py init --target <path>` (external `--root` tools; add `--full` for multi-module docs and `--self-contained` only for standalone CI), upgrade with `python3 scripts/project.py init --target <path> --sync` (release notes in [release-notes.md](docs/guides/release-notes.md)), and keep `template-project` internal names out of generated output. Owner: [adoption-and-synchronization.md](docs/contracts/adoption-and-synchronization.md) and [onboarding.md](docs/guides/onboarding.md) |

## 4. Direct Prohibitions Against Corner-Cutting

- **Run real execution paths and behavior checks**: Verify changes on real CLI commands, servers, UI screens, and downstream project transfer scenarios rather than relying only on unit tests or doc-extractor checks.
- **Finish authorized tasks cleanly**: Complete implementation, integration, and verification instead of stopping mid-task with a `"Next steps"` list unless a genuine product decision or hard blocker needs the human owner.
- **Keep independent review open, free of the author's explanations, and closed-loop**: Never pre-confine an independent reviewer to code details, feed the author's defense, skip architecture/consistency inspection, or declare a review complete before re-verifying fixes with the original reviewer and a fresh context.
- **Never treat unapproved drafts as owner sign-off, or push specialist details as fake choices**: Wait for explicit owner choice (with rendered visual previews/screenshots) on product or visual direction alternatives in `docs/design/`, while executing single-answer specialist UX/accessibility/layout fixes directly and inspecting real screenshots.
- **Prevent monoliths and catch-all folders**: Split oversized files by responsibility when they grow past line-budget reminders, prefer capability-named folders over vague `utils / helpers / common` folders, and keep component CSS out of global layout stylesheets.

## 5. Navigation & Verification Commands

Every project fact lives in one file and is linked mechanically by `scripts/`:

- **Load context before editing an unfamiliar file, doc, or module**:
  `python3 scripts/project.py context <path-or-id>`
- **Inspect project roadmap, directory map, and review accumulation**:
  `python3 scripts/project.py status` (`python3 scripts/project.py serve` shows the same information as a local web overview, specified in [docs/design/perspective-web.md](docs/design/perspective-web.md))
- **Run tests and rule checks** (Python 3.11+, or older Python with `tomli` installed):

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
python3 scripts/check_docs.py --strict
```

## 6. Copied Checkout Guard

Onboarding into another repository is incomplete while its `AGENTS.md` or
`docs-policy.toml` still identifies it as this template (`identity = "template"`)
and its git remote is not `https://github.com/aaaAlexanderaaa/template-project`.
