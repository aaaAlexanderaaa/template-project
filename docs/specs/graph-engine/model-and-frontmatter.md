---
id: graph.model
domain: graph-engine
kind: module-spec
summary: "Pure dataclasses, thin YAML frontmatter parser, Mermaid extractor, and external-fallback rule span reader."
promise: "Markdown frontmatter, headings, links, Mermaid blocks, and rule spans parse deterministically using only the Python standard library, falling back cleanly to template contracts when external repos omit local copies."
owns:
  - "scripts/projectlib/__init__.py"
  - "scripts/projectlib/model.py"
  - "scripts/projectlib/frontmatter.py"
  - "scripts/rule_reading.py"
depends_on: []
sources:
  - SRC-020
---

# Graph Model, Frontmatter Parser & Rule Reader

## 1. Purpose, Public Interface & Non-Goals

- **Public interface**: Dataclasses (`ProjectGraph`, `DomainSpec`, `ModuleSpec`, `DecisionRecord`, `SourceAnchor`, `Milestone`, `WorkTask`, `ValidationFinding`), `module_source_refs`, `match_path_pattern`, `matches_any_pattern`, `normalize_doc_roots`, `parse_frontmatter`, `extract_markdown_structure`, `has_inline_role_header`, and `RuleRepository(root, fallback_root)`.
- **Out of scope**: Disk filesystem walks over source trees, Git subprocess calls, HTTP handling, or TOML writes.

## 2. Parsing & Rule Preparation Flow

```mermaid
flowchart LR
  Raw["Markdown / Span Text"] --> Parse["parse_frontmatter + extract_markdown_structure"]
  Parse --> Slugs["Heading Slugs + required-reading Anchors + Mermaid Blocks"]
  Prep["read_rules.py prepare --concern ..."] --> Local{"Present in --root?"}
  Local -->|Yes| Emit["Print Target Rule Unit"]
  Local -->|No| Fallback["Resolve Authoritative Contract from template-project Fallback"]
```

## 3. State Ownership, Hard Invariants & Forbidden Couplings

- **Pure Base Invariant**: `model.py` and `frontmatter.py` accept text/values only and never import sibling `projectlib` modules or execute shell commands (`depends_on: []`).
- **External-Repo Fallback**: `RuleRepository` prioritizes files in `--root` (such as the adopting repository's own `AGENTS.md`) and resolves missing shared contracts or guides from `template-project` without requiring vendored copies or SHA-256 verification ceremonies.
- **Verification**: Covered by `tests/test_ssot_and_check_docs.py` and `tests/test_read_rules_and_onboard.py`.
