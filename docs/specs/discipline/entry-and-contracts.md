---
id: discipline.entry-and-contracts
domain: discipline
kind: module-spec
summary: "Root working agreement, single-source map, plain-language standard, five-part architecture rule, UI design gate, and open closed-loop independent review contract."
promise: "Every agent session follows plain direct rules covering five-part architecture, explicit owner approval on UI/product drafts, and closed-loop review."
owns:
  - "AGENTS.md"
  - "CONTRIBUTING.md"
  - "docs/README.md"
  - "docs/contracts/**"
depends_on: []
sources:
  - SRC-001
  - SRC-006
  - SRC-007
  - SRC-008
  - SRC-009
  - SRC-023
---

# Entry Rules & Engineering Contracts

## 1. Purpose, Narrow Interface & Non-Goals

- **Public interface**: Human/AI reading entry (`AGENTS.md`, `docs/README.md`) and topical contracts under `docs/contracts/` fetched selectively via `read_rules.py prepare --concern <slug>` or trigger table in `AGENTS.md`.
- **Out of scope**: Runtime Python execution (owned by `graph-engine`) and starter file copies transferred verbatim without adaptation (owned by `discipline.templates`).

## 2. Runtime Governance Loop & Failure Paths

```mermaid
flowchart LR
  Task["Incoming Task + User Request"] --> Triage["3-Perspective Check + Trigger Table (AGENTS.md)"]
  Triage -->|Touches UI/Product Direction| DesignGate["Screenshot-Backed Options + /grill in docs/design/ (Block Until Owner Picks)"]
  Triage -->|Clear Requirements or Specialist Detail| Execute["Implement + Sync Authoritative Owner Files + Screenshot Self-Check"]
  DesignGate -->|Approved| Execute
  Execute --> Verify["Run Stage-Matched Checks & Behavioral Scenarios"]
  Verify -->|Review Required| Indep["Open Review (Author Explanations Withheld)"]
  Indep -->|Defects Found| Execute
```

## 3. State Ownership, Hard Invariants & Forbidden Couplings

- **Single authoritative owners**: Normative rules live only in `AGENTS.md` and `docs/contracts/*.md`; language rules live only in `docs/README.md#language-standard`; version upgrade notes live in `docs/guides/release-notes.md`. Active documents keep only boundaries and decisions that still govern work today, retiring superseded trade-offs to `git` history (`ADR-014`).
- **Forbidden couplings**: Unapproved drafts in `docs/design/` or older UI code MUST NOT count as approval to implement a product/visual direction, and single-answer specialist UX/engineering judgments MUST NOT be pushed onto the owner as fake multiple-choice questions (`ADR-010`, `SRC-040`); reviewers MUST NOT receive author justifications or narrow code-only checklists before holistic inspection.
- **Verification**: Enforced mechanically by `read_rules.py` span integrity checks (with template fallback for external `--root` repos), `check_docs.py --strict`, and downstream sync checks in `tests/test_discipline_transfer_and_consistency.py`.
