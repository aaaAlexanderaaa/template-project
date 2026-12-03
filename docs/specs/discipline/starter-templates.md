---
id: discipline.templates
domain: discipline
kind: module-spec
summary: "Transferable bilingual starter templates (`AGENTS*.md`, `ARCHITECTURE*.md`, domain/module/surface specs, ADRs, independent review checklist, ledgers, and CI) copied by `project.py init`."
promise: "Downstream repositories inherit full engineering discipline rules, five-part architecture sections, owner UI approval gates, and open closed-loop review records with zero leaked template domains."
owns:
  - "templates/**"
depends_on:
  - discipline.entry-and-contracts
sources:
  - SRC-002
  - SRC-007
  - SRC-021
  - SRC-023
---

# Starter Templates for Adopting Projects

## 1. Purpose, Entrypoints & Non-Goals

- **Public interface**: Bilingual starter skeletons under `templates/` consumed exclusively by `project.py init` (`graph.bootstrap`) or manual repository onboarding (`docs/guides/onboarding.md`).
- **Out of scope**: Replacing host project business requirements or leaking `template-project` internal domain names (`graph-engine`, `perspective-ui`, `reference-app`) into product repositories.

## 2. Downstream Transfer & Validation Flow

```mermaid
flowchart LR
  Tpl["templates/* (EN & ZH Starters)"] -->|project.py init (minimal default)| MinRepo["New Repo: AGENTS.minimal + minimal docs-policy.toml (+ short README)"]
  Tpl -->|project.py init --full [--self-contained]| FullRepo["Full Repo: AGENTS + ARCHITECTURE + docs/ + optional headless scripts"]
  MinRepo -->|External check_docs --root| Smoke["check_docs.py --strict Passes Immediately"]
  Tpl -->|Missing Contract Rules| Fail["Blocked by discipline transfer tests"]
```

## 3. State Ownership, Hard Invariants & Forbidden Couplings

- **Core rule parity**: `templates/AGENTS.minimal*.md`, `templates/AGENTS*.md`, `templates/docs-readme*.md`, and `templates/ARCHITECTURE*.md` MUST retain core priorities, prior-art/leverage checks, UI approval gate, active-doc hygiene, and open closed-loop review from root agreements (with full templates additionally keeping five-part architecture and pre-edit context lookup).
- **Chinese downstream language boundary (`SRC-021`)**: When initialized with `--lang zh`, entry agreements, architecture/spec/decision/review templates, `work.toml`, directory labels, and CLI outputs are generated and validated in plain Chinese, while `docs/contracts/` and `docs/guides/` remain canonical English originals unless explicitly localized later.
- **Forbidden couplings**: Starter templates outside `templates/` MUST NOT contain unresolved `{{...}}` placeholders; copied downstream files MUST keep `[project].identity = "product"` and clean `tests/` / `src/` directories so default commands work on Day 0.
- **Verification**: Validated by `test_discipline_transfer_and_consistency.py` across both `--lang en` and `--lang zh`.
