---
doc_type: guide
status: current
authority: guidance
---

# Research, Source Discovery & Capability-Preserving Access

For full multi-pass domain investigation, knowledge-base population, or contested
topic synthesis, load the portable self-contained skill
[.agents/skills/deep-research/SKILL.md](../../.agents/skills/deep-research/SKILL.md).
This guide states the baseline defaults for everyday engineering research and
safe access fallbacks.

## 1. Reuse First, Then Multi-Line Primary Research

When investigating unfamiliar frameworks, architecture patterns, external
domains, or open-ended design trade-offs:

1. **Reuse verified sources before searching from scratch**: Check this
   repository's own evidence records and source ledgers first, check any shared
   external source catalog available in the workspace, and survey mature public
   standards or datasets—then focus fresh discovery on the remaining gaps.
2. **Check primary sources across multiple lines**: Prefer official
   documentation, specifications, actual repository source code, regulatory
   filings, and reproducible experiments over secondary summaries. Pair formal
   references with living practitioner communities (issue trackers, vertical Q&A,
   author links), public `SKILL.md` workflow repositories (extracting working
   endpoints and pitfalls without running unaudited scripts), and colloquial or
   native-language failure terms so academic or SEO blind spots do not skew the
   picture.
3. **Separate discovery weight from settlement weight**: Use forums, search
   aggregators, wire syndications, and AI-summary shells to surface leads and
   counter-arguments, but always jump back to the original primary record to
   verify numbers, dates, versions, and denominators before settling a claim.
   Compare peer reasoning tools (such as sequential well-contextualized
   `Ask ChatGPT` queries when available) to challenge blind spots.
4. **Deliver plain trade-offs and persist reusable sources**: Present clear
   options stating what each pattern is, how it works, what problem it solves,
   and what cost it adds at the project's current `stage`. Record newly verified
   domain-specific sources in this repository's evidence/source ledger, and
   promote durable cross-project hubs back to any shared source catalog in the
   workspace.

## 2. Capability-Preserving Fallbacks

When an external site, tool, bridge, or command fails:

- **Prefer official open APIs and clean text endpoints over brittle scraping**:
  When a public web frontend returns a JS empty shell or WAF `403` block, switch
  to the publisher's official public REST/form API, structured data feed,
  `/llms.txt` documentation index, or upstream Git tag—or locate the exact page
  via external `site:` search before inspecting it in a normal browser.
- **Distinguish transient failures from hard boundaries**: Switch cleanly on
  transient routing or tool errors to an alternate local or search source with
  equivalent evidence quality. Never bypass access controls, sandboxes,
  paywalls, or CAPTCHA/bot gates; report the exact block and mark the affected
  evidence boundary plainly while completing unaffected work.
