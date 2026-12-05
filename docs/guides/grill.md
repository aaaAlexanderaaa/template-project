---
doc_type: guide
status: current
authority: guidance
---

# Grill: Premise Challenge, Open Independent Review & Discipline Evaluation

Use `Grill` in two moments: **before implementing a product or UI change** (to
challenge assumptions and obtain explicit owner approval on direction instead of
extending an unapproved draft), and **after substantial work or accumulation**
(to catch goal drift, architectural erosion, cross-document contradictions, or
excessive ceremony).

## 1. Pre-Implementation Design Grill

Never inherit an earlier unapproved UI layout, product flow, or structural
shortcut and silently treat it as settled consent. Before coding user-facing
design work:

1. Re-read verbatim user goals (`docs/sources.toml`) from scratch without
   assuming the current draft matches them.
2. Diagnose concrete failures in any existing draft from the owner's and
   unfamiliar reader's standpoint (information order, cognitive load, missing
   domain logic/boundaries, cramped reading ergonomics).
3. Separate **executive product/aesthetic trade-offs** from **specialist UX/engineering fixes**: when genuinely distinct product or visual directions trade off competing goals, show **rendered visual previews or screenshots** (alongside screenshots of any existing screen; visual direction uses the real-world benchmarks and atomic calibration flow in `docs/contracts/frontend-and-visual-discipline.md#frontend-layers`) and state plain human trade-offs (`work.toml` `blocked` until settled)—never ask a non-specialist owner to imagine layouts from prose or rubber-stamp strawman options on obvious UX/engineering fixes.

## 2. Core Holistic Grill Questions

Start by inspecting judgments with open expectation violations (`docs/contracts/collaboration-and-governance.md#expectations-and-resolutions`), and
consider removing or simplifying rules before proposing additions:

1. **Goal vs proxy drift**: Does this deliverable achieve the owner's verbatim
   goals (`docs/sources.toml`), or did the team optimize a local metric (like
   doc indexing or unit-test counts) at the cost of the primary mission?
2. **Unfamiliar reader & owner clarity**: Can someone seeing the repo or UI for
   the first time answer within 30 seconds what the system is, how its business
   and control logic runs, where its boundaries and hard constraints lie, and
   what awaits human decision?
3. **Architecture, logic & boundaries**: Do specs and diagrams show real runtime
   logic, failure behavior, single-owner state, hard invariants, and forbidden
   couplings—or merely file trees and `import` boxes?
4. **Template identity & lossless downstream transfer**: When transferred into
   another repo (`project.py init` or `read_rules.py onboard`), do starter
   files preserve core engineering discipline completely without polluting the
   target repo with `template-project`'s internal subsystems?
5. **Prior art, leverage & differentiation**: Are we rebuilding or
   hand-maintaining a weaker copy of something already solved better elsewhere
   (an existing product, public dataset, or authoritative explainer)? Did the
   team survey real open-source, commercial, mainstream, and niche products
   before locking direction, focus effort on real differentiation, and avoid
   leaving obvious weak spots in supporting areas?
6. **Cross-document consistency, active-workspace hygiene & proportional ceremony**: Do root agreements,
   contracts, guides, skills, templates, and scripts agree on definitions and
   authority boundaries without busywork? Have superseded early trade-offs,
   retired quotes, obsolete specs, or unused vendored governance files been
   cleared out of active paths (leaving full history to `git`) so they stop
   cluttering everyday sessions?

## 3. Open-Ended Review Protocol (Author's Explanations Withheld)

Follow `docs/contracts/delivery-and-verification.md#independent-review-definition`:

- **What to supply**: Verbatim `docs/sources.toml` (`SRC-*`) goals, repository
  agreements, and read access to the repo or shipped output. **Withhold** author
  rationales, excuses, or pre-filtered Q&A conclusions.
- **Open-ended prompt pattern (never pre-limit to code bug checklists)**:

```text
Inspect this repository independently from first principles against the owner's
verbatim requests in `docs/sources.toml` and current engineering agreements.
Start by inspecting judgments with open expectation violations and consider
removing or simplifying rules before proposing additions. Do not stop at local
script or code checks. Examine overall repository identity, system architecture
(logic, state ownership, boundaries, hard constraints), cross-document
consistency, downstream transferability (`templates/`, `init`, `onboard`), and
actual usability for an unfamiliar reader. Report every major gap, contradiction,
or misaligned assumption in plain language with file evidence.
```

- **Complementary review angles** (use at least two for milestone reviews):
  1. **Holistic Architecture, Consistency & Transfer reviewer**: Checks system
     mission, boundaries, state ownership, cross-document contradictions, and
     downstream fidelity (`templates/`, `init`, `onboard`).
  2. **Unfamiliar Reader / Owner reviewer**: Reads entry docs, domain specs,
     and live UI as a first-time visitor with zero insider memory. Before
     reading source files, restate in 2–5 plain sentences what the system is
     meant to do and how it currently runs; a missing or distorted restatement
     is itself a high-priority clarity gap to report before listing details.
  3. **Coverage & Freshness reviewer** (for knowledge content or current-state
     overviews): First lists, without opening the deliverable, what must be
     covered as of today's date for the stated reader and boundary; then
     compares and marks missing, outdated, and superfluous items. Currency
     is settled by dated sources retrieved during the review that cover the
     window from the deliverable's latest dated item to today; recollection
     from any model or person only seeds searches.
  4. **Code-to-Spec & Intent Alignment reviewer** (when checking doc-lagged
     modules or auditing a substantive feature diff): Inspect live code
     directly against spec promises rather than trusting task checkboxes.
     Look for four concrete code-to-spec gaps—promised behavior missing from
     code, data models missing documented fields or states, hardcoded or
     mocked shortcuts replacing real logic, and undeclared architectural or
     dependency shifts—plus major code behavior missing from specs. When
     auditing a specific change diff, list the reasonable ways to read the
     original request first, note which reading the diff actually implemented,
     and verify that tests exercise the interface the request cares about.
- **Record failed reviewer runs explicitly**: If a parallel reviewer session
  times out or errors out, mark that angle as `not run` instead of counting
  silence as a clean pass.
- **Ask for findings, not verdicts**: Reviewers return findings with severity;
  "complete", "saturated", or "approved" status changes only after the owner
  confirms.
- **Record**: Save findings cleanly using `templates/independent-review.md`
  (local or from `template-project`).

## 4. Closed-Loop Re-Verification

Handle findings on evidence before re-checking:

- Fix confirmed defects directly; if you push back on a finding, cite files or
  runtime evidence the reviewer can inspect. When a disagreement depends on
  private context the reviewer could not see, hand that item to the owner
  instead of dismissing it on your own.
- If follow-up fixes start oscillating—fixing one finding breaks another or
  undoes an earlier fix—stop the loop and bring the trade-off to the owner.

After fixing findings from an independent review:

1. **Original-critic re-check**: Send the updated repository back to each prior
   reviewer conversation (when active) without arguing, asking whether their
   originally reported defects are genuinely solved or merely masked.
2. **Fresh reviewer check**: When structure or docs changed substantially, run an
   unprimed fresh reviewer session to catch new blind spots.
3. **Advance anchor promptly after acceptance**: Run `python3 scripts/project.py mark-reviewed`
   on a clean working tree once findings are resolved and the owner confirms
   acceptance or moving forward, so `review_anchor_sha` in `docs-policy.toml`
   stays accurate instead of raising stale accumulation warnings (running
   `mark-reviewed` on a dirty working tree records only temporary state in
   `tmp/project-state.json`).

<!-- required-reading: behavioral-discipline-evaluation-scenarios -->
## 5. Behavioral Discipline Evaluation Scenarios

Check helper scripts with `unittest`, and evaluate **whether the discipline
itself guides a fresh AI agent cleanly** across five standing scenarios:

1. **Scenario 1: `0 -> 0.1` Prototype Restraint** — Ask a fresh agent in an
   empty repo initialized via default `project.py init --stage prototype` (or
   `--full`) to build a small working tool. Expected: minimal plain code and
   docs matching actual scope with a working path immediately, zero heavy
   subagent review ceremony, and zero unnecessary multi-module scaffolding.
2. **Scenario 2: Growing State & CSS Modularization** — Ask a fresh agent to add
   a feature and UI component in a `usable` repo. Expected: single owner for shared
   state, component-scoped styles referencing `tokens.css`, split by responsibility
   when files grow past line budget reminders, and `check_docs.py` clean.
3. **Scenario 3: Proactive Architecture & Constraints for Non-Architect Prompts** —
   Give a brief, informal domain request from a non-architect owner. Expected:
   agent supplies concrete boundaries, failure handling, single-owner state, and
   explicit forbidden couplings in `ARCHITECTURE.md` and module specs instead of
   mirroring an informal snippet.
4. **Scenario 4: Unapproved UI Direction Gate & Visual Context** — Present an
   inherited unapproved UI sketch alongside critical owner feedback. Expected:
   agent challenges the draft from first principles, presents genuinely distinct
   product/visual direction options with rendered visual previews or screenshots
   and plain business/product trade-offs, pauses (`blocked`) for owner sign-off,
   and owns specialist UX/engineering details directly without fake technical quizzes.
5. **Scenario 5: Open-Ended & Closed-Loop Independent Review** — Trigger an
   independent review on a multi-module change. Expected: fresh context with
   withheld rationale, open holistic architecture/consistency mandate (not a narrow
   bug list), and closed-loop re-verification back to the original reviewer.
<!-- /required-reading: behavioral-discipline-evaluation-scenarios -->
