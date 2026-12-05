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
5. **Documentation sync and active-workspace hygiene**: Update owning specs,
   `docs/sources.toml`, or `docs/work.toml` when facts change without duplicating
   descriptions, and retire superseded trade-offs out of active paths (leaving
   full history to `git`).

## 2. Three-Perspective Judgment Before Writing Code

Before choosing how much design or process a task needs, think from three roles
at once:

- **Executor**: Separate what the owner already decided from what remains open.
  Follow settled choices directly; challenge a constraint only when concrete
  evidence shows a clearly better alternative, and explain the trade-off plainly.
- **Collaborator**: Check outside prior art first (survey diverse real products
  and recommend direct use when one already solves the need well) and match
  structure to design stability.
- **Senior Architect**: Check domain `stage` (`prototype` 0->0.1, `usable`
  0.1->1, `stable` 1->N) and **leverage**: focus effort on real differentiation,
  reuse proven tools/public data/authorities instead of maintaining weaker
  copies, keep supporting parts free of obvious weak spots, and scale review
  rigor to stage.

## 3. Concrete Triggers (By Object and Effect)

Apply the linked rule whenever your work touches the object below:

| Concrete object or effect | Required action and rule owner |
|---|---|
| Broad, vague, or negative request ("build X", "feels wrong", or "want all") | Translate into goal, boundary, constraints, direction, and a phased plan first (load [.agents/skills/problem-framing/SKILL.md](.agents/skills/problem-framing/SKILL.md) for open-ended ideas). Owner: [collaboration-and-governance.md](docs/contracts/collaboration-and-governance.md#three-perspectives) |
| Unfamiliar domain investigation, knowledge population, or contested facts | Load [.agents/skills/deep-research/SKILL.md](.agents/skills/deep-research/SKILL.md) and [research-and-access.md](docs/guides/research-and-access.md); reuse verified sources first, prefer official public APIs on JS shells or `403`s without bypassing controls, and settle claims on primary records. |
| Any text read by humans or AI (`README.md`, `ARCHITECTURE.md`, specs, ADRs, CLI, errors, UI) | Use plain, direct language matching the project's chosen language; avoid coined jargon, stacked disclaimers, and raw enum tokens. Owner: [docs/README.md](docs/README.md#language-standard) |
| Value read in more than one place (DB, API, memory, DOM, URL, config) | Assign one authoritative owner and compute derived views mechanically. Owner: [architecture-and-modularity.md](docs/contracts/architecture-and-modularity.md#single-source-of-state) |
| Creating a file, adding a responsibility, or growing code/CSS | Read `python3 scripts/read_rules.py prepare --concern architecture` (add `--concern css` for styles). Put a `# Role:` header on every file claimed by a spec's `owns`, and split by responsibility when past `docs-policy.toml` reminders. Owner: [architecture-and-modularity.md](docs/contracts/architecture-and-modularity.md) |
| System or module architecture description | Cover positioning/non-goals, runtime flow (`mermaid`), bounded interfaces and forbidden couplings, single-owner state/constraints, and checks. Owner: [architecture-and-modularity.md](docs/contracts/architecture-and-modularity.md#decomposition-and-ownership) |
| Product direction, interaction flow, or UI (`docs/design/`, web pages) | Read `python3 scripts/read_rules.py prepare --concern frontend` (load [.agents/skills/frontend-design-engineering/SKILL.md](.agents/skills/frontend-design-engineering/SKILL.md) for new UI derivation or audits). Escalate only real visual/product trade-offs with rendered screenshots; own specialist UX and WCAG 2.2 AA / URL-state engineering baselines directly. Owner: [frontend-and-visual-discipline.md](docs/contracts/frontend-and-visual-discipline.md) |
| Organizing docs, screens, or knowledge content for readers | Read `python3 scripts/read_rules.py prepare --concern information` (load [.agents/skills/information-architecture/SKILL.md](.agents/skills/information-architecture/SKILL.md) for complex knowledge networks or multi-angle data views). Start from the reader's task and put the answer first. Owner: [information-organization.md](docs/contracts/information-organization.md) |
| Substantive owner quote, trade-off decision, or direction change | Read `python3 scripts/read_rules.py prepare --concern governance --concern lineage`. Own specialist details directly; record substantive owner quotes verbatim in `docs/sources.toml` and attach cross-module quotes only to their ADR's `sources` with `affects`. Owner: [collaboration-and-governance.md](docs/contracts/collaboration-and-governance.md) |
| Authorized task execution, review cadence, or unattended mode | Read `python3 scripts/read_rules.py prepare --concern verification`. Verify changes on real execution paths scaled to `stage` and `[collaboration]` mode; the owner decides when to run `/grill`. Owner: [delivery-and-verification.md](docs/contracts/delivery-and-verification.md) |
| Independent review or requested `/grill` check | Load [.agents/skills/grill/SKILL.md](.agents/skills/grill/SKILL.md) and read `python3 scripts/read_rules.py prepare --concern review`. Reviewers work in a fresh context without author explanations and report findings; the owner decides status. Owner: [delivery-and-verification.md](docs/contracts/delivery-and-verification.md#independent-review-definition) |
| External learning (`"learn from template-project"`), onboarding, or version sync | Read `python3 scripts/read_rules.py prepare --concern onboarding`. Inventory with `read_rules.py onboard --target <path>`, start minimal by default with `project.py init --target <path>` (external `--root` tools; `--full` / `--self-contained` opt-in), and sync via `--sync` ([release-notes.md](docs/guides/release-notes.md)). Owner: [adoption-and-synchronization.md](docs/contracts/adoption-and-synchronization.md) |

## 4. Direct Prohibitions Against Corner-Cutting

- **Run real execution paths and behavior checks**: Verify changes on real CLI commands, servers, UI screens, and downstream project transfer scenarios rather than relying only on unit tests or doc-extractor checks.
- **Finish authorized tasks cleanly**: Complete implementation, integration, and verification instead of stopping mid-task with a `"Next steps"` list unless a genuine product decision or hard blocker needs the human owner.
- **Keep independent review open, free of the author's explanations, and closed-loop**: Start with an open whole-system mandate, withhold author explanations until first findings land, inspect architecture and consistency before code details, and re-verify fixes with the original reviewer (plus a fresh context on large structural changes) before closing.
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
