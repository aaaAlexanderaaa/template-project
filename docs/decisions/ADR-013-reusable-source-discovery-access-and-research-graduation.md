---
id: ADR-013
kind: decision
status: current
title: "Graduate reusable source discovery, reuse-first compounding, public skill reverse-lookup, and official-API access fallbacks into portable deep-research skill"
sources:
  - SRC-048
affects:
  - discipline.entry-and-contracts
  - discipline.guides-and-skills
  - discipline.templates
  - perspective.server
supersedes: []
---

# ADR-013: Reusable Source Discovery, Reuse-First Compounding & Portable `deep-research` Graduation

- **Context & problem**:
  1. While validating external source discovery and maintenance in a companion
     source-catalog project and evaluating how an adopting knowledge project
     fills a domain (such as an English writing module or an AI knowledge map),
     three structural gaps surfaced in `template-project` (`SRC-048`):
     - **Downstream projects lacked bundled source-discovery craft**:
       `.agents/skills/deep-research/SKILL.md` lived only as an optional add-on
       excluded from `project.py init` / `--sync`, and it stated high-level
       primary-source rules without operational multi-line discovery tactics
       (countering academic/SEO bias, mining living communities and podcasts,
       reverse-looking up public `SKILL.md` repositories for working endpoints,
       switching to native-language queries, or separating discovery weight from
       settlement weight).
     - **No reuse-before-rediscover rule**: Fresh research sessions tended to
       search from scratch as if prior verified work never existed, ignoring
       sources already verified in the current project's evidence ledgers or in
       a shared external source catalog, and leaving newly verified sources
       buried in chat transcripts rather than persisted by reuse radius.
     - **No three-layer ownership boundary for sources vs. methods**: Copying a
       personal catalog of 100+ domain links into `template-project` would
       pollute downstream repos and cause multi-copy drift, while keeping all
       general source-discovery and access-fallback craft outside
       `template-project` left downstream repos dependent on a host machine's
       sibling directories.

- **Chosen approach**:
  1. **Establish clean three-layer ownership (methods vs. shared catalog vs.
     project-local vertical sources)**:
     - **`template-project`** owns the stateless, self-contained **general
       source-discovery, reuse-first, and access-fallback craft** synced to
       every downstream repository.
     - **A separate shared external source catalog** (when maintained by the
       owner in their workspace) owns durable cross-project hubs, personal
       subscriptions, and experimental playbooks—never copied wholesale by
       `init` / `--sync`.
     - **Each adopting product repository** owns its domain-specific vertical
       source ledgers and verified knowledge deliverables, reusing prior
       verified sources first and promoting only cross-project durable hubs
       back to any shared catalog.
  2. **Upgrade `.agents/skills/deep-research/SKILL.md` and graduate it to a
     core portable skill transferred by `init` / `--sync`**:
     - Keep one cohesive skill rather than splitting overlapping `research` and
       `source-discovery` skills: integrate **Reuse Before Rediscover** (check
       project ledgers -> shared workspace catalog -> mature external
       compilations before fresh discovery), **Multi-Line Source Discovery**
       (formal authorities, living practitioner communities & podcast show notes,
       public `SKILL.md` reverse-lookup without executing unaudited scripts,
       and colloquial/native-language friction queries plus three cross-domain
       entry angles), **Two-Weight Source Triage** (discovery weight vs.
       settlement weight, layered handling of derived/mixed sources, and
       official public REST API / `/llms.txt` fallbacks for JS shells or 403s
       without bypassing auth/paywall/bot controls), and **Mental-Model
       Delivery + Tiered Source Persistence**.
     - Promote `"deep-research"` from `checkout_sanitizer.py`'s stripped
       add-on list into `init_repo.py`'s core synced skills tuple so every
       initialized or synced project becomes self-contained.
  3. **Align entrypoints, guides, tests, and version metadata**:
     - Add a concise research/source-discovery trigger row in `AGENTS.md`,
       `templates/AGENTS.md`, and `templates/AGENTS.zh.md` pointing to
       `.agents/skills/deep-research/SKILL.md` and
       `docs/guides/research-and-access.md`.
     - Refresh `docs/guides/research-and-access.md`, `README.md`,
       `README_CN.md`, `docs/guides/onboarding.md`,
       `docs/specs/discipline/guides-and-skills.md`,
       `docs/contracts/adoption-and-synchronization.md` (`2026.11.9` release
       notes), `scripts/projectlib/checkout_sanitizer.py` (`ADR-013`),
       `docs/work.toml` (`T-216`), `docs-policy.toml` (`2026.11.9`), and
       transfer/self-containment assertions in
       `tests/test_discipline_transfer_and_consistency.py`.

- **Trade-offs & rejected alternatives**:
  - **Bundling a live 100+-entry source catalog inside `template-project`**:
    Rejected because syncing stateful personal/curated link directories across
    unrelated product repos breaks single-source ownership and bloats templates.
  - **Creating a second standalone `source-discovery` skill beside
    `deep-research`**: Rejected to avoid overlapping triggers and duplicated
    verification rules; discovery, access fallback, triage, and synthesis belong
    to one continuous research loop.
  - **Hardcoding a private sibling directory name inside `deep-research`**:
    Rejected per `SRC-027` / `SRC-036` / `SRC-045`; portable skills stay
    strictly repository-neutral and reference any shared workspace source
    catalog generically.

- **Expectation**:
  1. Any repository initialized or synced with `2026.11.9` receives a
     self-contained `.agents/skills/deep-research/SKILL.md` with zero leaked
     template or private repository references.
  2. When investigating an unfamiliar domain or populating a knowledge module,
     agents check existing project ledgers and any shared workspace catalog
     before searching from scratch, discover across authorities, communities,
     public `SKILL.md` repos, and local-language/friction queries, switch to
     official public APIs when frontends return JS shells or 403s, settle
     claims only on primary records, and persist newly verified sources at the
     matching reuse layer.
  *Wrong if* agents still start domain research from blank web searches while
  ignoring verified project/workspace sources, rely solely on textbooks or AI
  summary wrappers, execute unaudited third-party skill scripts, or dump
  one-off article links into a cross-project catalog.
