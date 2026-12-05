---
name: deep-research
description: Run structured, primary-source research for unfamiliar domains, knowledge bases, fast-moving fields, or contested topics—reusing verified prior sources first, running multi-line discovery (meta-directories, living communities, public agent skills, native-language queries), using official-API access fallbacks, separating discovery weight from settlement weight, and persisting reusable sources by scope.
---

# Deep Research & Reusable Source Discovery

Use this skill whenever a task requires real investigation rather than quick syntax lookup: mapping an unfamiliar domain, populating a knowledge base, surveying a fast-moving field, or evaluating a contested technical, business, or social question. It is self-contained and works in any repository.

## 1. Frame the Question, Reader, and Boundary First

Before searching or drafting an outline, fix four facts:

1. **Named reader and job**: Who reads the result, what baseline do they already have, and what mental model or decision do they need afterward?
2. **Scope boundary and as-of date**: State what sits inside the boundary, what stays out, and today's date for any current-state claim.
3. **High-value inquiry questions** (use what fits the material; never force a mechanical template):
   - What scattered public facts or conflicting definitions do readers usually miss or fail to cross-check?
   - What angle, affected group, shifted cost, incentive, or practical failure sits outside the two loudest camps?
   - What 1–2 reusable mechanisms explain why the pattern happens, and where do those mechanisms stop working?
4. **Separate durable structure from volatile catalogs**: When a topic mixes stable mechanisms with a fast-changing list of products, models, tools, or vendors, plan them as two linked layers with explicit inclusion and retirement criteria for the volatile layer.

## 2. Reuse Before Rediscover (Respect Verified Past Work)

Do not start every research task from zero as if previous work never happened. Check three existing asset layers in order before running broad discovery:

1. **This project's own source ledger and evidence records**: Reuse already verified websites, standards, datasets, and authoritative references from earlier passes in the repository.
2. **A shared external source catalog or playbook library** (when one exists in the workspace or user environment): Pull its verified hubs, known access workarounds, and query patterns first so proven work compounds across projects.
3. **Mature external compilations and open rule sets**: Check published standards, curated reference directories, open datasets, and strong open-source rule libraries before rebuilding coverage from scratch.

Spend fresh discovery effort on the **real gaps** those existing layers leave open.

## 3. Multi-Line Source Discovery (Counter Academic & SEO Blind Spots)

Treat reusable **sources as craft**—not one-off articles, but durable ways to reach high-signal facts (public databases, living communities, named practitioners/blogs/podcasts, meta-directories, public agent skills, and reusable query patterns). To avoid sliding into textbook-only or SEO-farm summaries, start on four parallel lines:

1. **Formal authorities & meta-directories**: Official specifications, source repositories, regulatory/procurement filings, standards bodies, open scholarly citation graphs, and expert curated directories.
2. **Living practitioner communities & people networks**: Vertical forum pinned guides and community wikis, high-signal Q&A threads, practitioner blogs/blogrolls/OPML lists, and deep podcasts (read episode show notes first to extract guest names, books, and primary links instead of transcribing hours of audio). Expand outward from verified people, references, and citation chains rather than repeating names already in memory.
3. **Public Agent Skills & workflow repositories**: Search public `SKILL.md` packages (plus their `references/` and `scripts/` on GitHub or public skill registries) for the target domain or platform to see how others already solved data access—key-free official API endpoints, required headers, query parameters, and documented edge cases. **Read them as discovery leads only**: never blindly install or execute unaudited third-party scripts, and verify every endpoint and claim independently.
4. **Everyday friction & native-language queries**: Pair formal terms with colloquial pain/migration/failure words (what breaks, why users switched, hidden pricing or edge cases). For non-English regions or industries, switch to local-language official and practitioner terms rather than relying on secondary English summaries.

When an opaque domain lacks obvious directories, cut straight to three cross-domain primary angles:
- **Public oversight & independent rulings**: audit reports, enforcement actions, ombudsman/ADR rulings (showing both sides' statements), and freedom-of-information archives.
- **Post-deployment field evidence & near-miss logs**: post-occupancy/field evaluations, anonymous incident reports, community repair logs, and mandatory recall records.
- **Local-language registries**: national industry/product classifications, regional journal indexes, and trade-association annual statistical bulletins.

**Search to discover, not just to confirm**: Use human or model recollection only to seed searches, and settle claims on retrieved primary records. For fast-moving or current-state topics, run date-anchored discovery queries (`"releases since <date>"`, release trackers, latest annual filings) through today, recording queries, publication dates, and retrieval dates.

## 4. Two-Weight Source Triage, Dialectical Checks & Access Fallbacks

- **Separate Discovery Weight from Settlement Weight (no single static score)**: Roughly gauge a source on *coverage, exclusivity (what only it holds), signal-to-noise, and freshness*, then weight it by stage:
  - *Discovery stage*: prioritize exclusivity, coverage, and freshness; tolerate noisy forums or search aggregators while filtering noise in the background.
  - *Settlement stage*: prioritize primary records, raw tables, and high signal-to-noise. Secondary summaries, AI-summary shells, and unverified forum posts carry **zero settlement weight**—always jump back to the original filing, paper, or specification before finalizing claims.
- **Handle mixed and derived sources by layer**: Use wire syndications, press releases, filing AI-summary wrappers, and mixed-quality Q&A threads as routing layers to locate the primary release, date, and author; count syndicated copies of the same wire as one source; verify software versions, dates, units, and denominators on the original record.
- **Read the other side and the response layer**: Check critical reviews, comment threads, replication failures, issue trackers, and later developments. On contested questions, identify who gains, who pays, who is absent, and which conflicts are factual versus value trade-offs—never manufacture false balance when evidence refutes one side.
- **Separate exact facts from multi-definition open data**:
  - *Exact facts* (code metrics, regulatory limits, UI counts, reproducible benchmarks): verify strictly against authoritative inputs and keep numbers internally consistent.
  - *Multi-definition open data* (market size, historical series, social/policy indicators): lay differing sources and premises side by side, discard clear errors, preserve honest ambiguity where open records stop, and never invent arbitrary composite scores (such as hand-tuned 0–100 weights) without empirical backing.
- **Capability-preserving access fallbacks**:
  - When a public web page returns a JS shell or WAF/403 block, prefer the publisher's **official public REST/form API**, structured data feed, `/llms.txt` documentation index, or upstream Git source tag—or locate the exact page via external `site:` search before inspecting it in a normal browser.
  - For transient tool or routing failures, switch to an alternate search or local source with comparable evidence quality.
  - For hard authentication walls, paywalls, or anti-bot/CAPTCHA gates, **never attempt to bypass them**—report the exact block and mark the affected evidence boundary plainly while completing unaffected research.

## 5. Mental-Model Delivery, Coverage & Tiered Source Persistence

- **Deliver a clear mental model, not a raw link dump**: Read across the gathered lines, strip noise and duplicate syndications, cross-check definitions, and present the core mental model, key disagreements, limits, and decision context—attaching primary sources inline as drill-down anchors. Borrow strong existing explainers by link rather than rewriting introductory textbook material.
- **Date time-sensitive facts & run expectation-first coverage checks**: Attach as-of dates to fast-changing claims (marking unverified current-state claims `currency unverified as of <date>`). Before claiming completeness, list from retrieved sources what a capable reader expects covered within the boundary as of today and account for each major item as `included`, `merged`, `known gap`, or `excluded (with reason)`.
- **Persist verified sources by reuse radius (never leave good sources buried in chat)**:
  - *Project-local vertical sources* (specific to one product domain, module, or study) -> record them in the project's own structured source ledger or evidence docs so future passes in the same repository reuse them immediately.
  - *Cross-project reusable hubs & general query/access patterns* -> when a shared external source catalog exists in the workspace, promote verified durable hubs and playbooks back to it while keeping one-off event citations in the project's own notes.

## Quick Self-Check

1. Did you check existing project ledgers, any shared source catalog, and mature external compilations before starting fresh searches?
2. Did discovery span beyond textbooks/memory across authorities, living communities, public `SKILL.md`/workflows, and native-language or colloquial friction terms?
3. Are final claims settled on primary records (with publication/retrieval dates and verified denominators) rather than AI summaries or unverified forum hearsay, and did you check counter-arguments?
4. When hitting JS shells or 403s, did you use official public APIs or sanctioned fallbacks without bypassing auth/paywall/bot gates?
5. Are exact facts consistent while multi-definition open figures appear side by side with premises and zero fabricated composite scores?
6. Does the output deliver a clear mental model for the named reader, and are newly verified reusable sources persisted at the right layer (project-local vs. cross-project shared catalog)?
