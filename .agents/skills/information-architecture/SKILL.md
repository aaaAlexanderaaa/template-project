---
name: information-architecture
description: Design clear, high-leverage, scalable structures for complex knowledge bases, multi-angle data explorations, and large documentation systems—checking outside leverage first, choosing prose, tables, or exploded-view layouts strictly by what is easiest to understand, and keeping all views tied to one shared model.
---

# Information Architecture

Use this skill when structuring a complex knowledge base, a multi-angle data exploration, a large documentation set, or an information-dense product. It is self-contained and works in any repository.

## 1. Prerequisite Gate: Positioning, Leverage & Depth

Before designing layouts or schemas:

- **Confirm direction first**: If goal, boundary, differentiation, or whether an existing product already solves the need is still unsettled, run `problem-framing` first (and survey strong open-source, commercial, mainstream, and niche products before inventing from scratch).
- **Borrow leverage instead of maintaining weaker copies**: Where mature public datasets, tools, or primary authorities already exist, sync or link them directly so supporting areas stay solid without hand-maintained low-grade duplicates.
- **Check material depth before layout polish**: Do not tune presentation on sparse placeholders or thin one-line entries; build real coverage or connect real public data first.

## 2. Comprehension First & One Shared Model

Easy understanding is the goal; visualization is only one tool. Pick the form from the reader's job:

- **Answering a concrete "why" question or guiding an argument** -> A plain **essay with inline references or footnotes** to underlying items usually reads more naturally than a flowchart.
- **Comparing real numbers across many items** -> Sync public primary data into a **dense, sortable table or focused comparison chart** linked back to core concepts, rather than hand-typing a sparse partial table.
- **Showing a large system's whole shape, relative sizes, nested parts, or multi-dimensional distribution** -> Use an **exploded-view layout or spatial map** (Section 3).
- **Showing rules, procedures, or large manuals** -> Use a **single-source top map and task-based pages** rather than forcing a graph view.

**Keep every view tied to one shared model**: Overview, questions, timeline, and comparison must project **the same underlying items** with consistent names, core visual markers, and two-way jump paths back to the main structure. If a chart looks like a standalone graphic from another website and cannot connect cleanly back to the shared items, wire it into the model or replace it with a link to a better external chart—never stack unrelated charts on one page.

## 3. When an Exploded View Fits: Target Capabilities & Balance

Think of a mechanical exploded drawing: put together, it shows the whole machine; pulled apart along a clear axis, it shows parts and connections without losing where each piece belongs. When a spatial or multi-level view genuinely beats plain text, aim for five observable reader capabilities regardless of specific layout:

1. **Whole shape at a glance**: Without clicking, a first-time reader sees the major areas, their real size/density, and how they relate in space (never equal-sized empty boxes hiding real scale).
2. **Open along a clear axis without losing place**: Drilling in or separating layers (by hierarchy, prerequisite/cause, time, or role) shows how parts fit and connect across areas while keeping overall position visible.
3. **Readable leaf, adaptable pace, honest limits**: Every item explains plainly without stacking unexplained jargon; beginners can expand prerequisite steps while experienced readers fold them; out-of-scope foundations stop cleanly and link to primary external authorities.
4. **Same items across angles**: Switching views keeps item identity, core markers, and any tracked focus intact.
5. **Survives order-of-magnitude growth**: Growing from dozens to hundreds or thousands of items works via local additions, internal subdivision, and space-adaptive detail without reshuffling learned positions or reading the whole set on every edit.

Stay between doing too little and overbuilding:

| Area | Too shallow (misses the goal) | Balanced target (aim here) | Over-engineered (hurts clarity and cost) |
|---|---|---|---|
| **Zoom & opening** | Separate page jumps; readers guess location from breadcrumbs | **Discrete, readable levels** (or separated layers) with smooth transitions, neighbor context, or a small locator | Free-flying 3D clouds or bouncing force graphs where text blurs and orientation breaks |
| **Connections** | Relationships omitted, leaving an isolated tree or flat wiki | **Summary flow at overview, exact links on focus/local view**, dimming the rest | Dumping hundreds of crossing lines onto the default overview |
| **Visual channels** | Boxes and text only; color repeats position | **A small set of distinct, non-overlapping channels per view** (position, area, hue, lightness/fill each carrying one property) | Crowding every mark with competing colors, shapes, sizes, dashes, shadows, and motion |
| **Density & steps** | Empty summary boxes or jargon-packed blurbs | **Real scale and key landmarks at overview; foldable prerequisite steps in depth** | Rewriting whole textbooks inside the tool or printing full summaries at top |
| **Engineering effort** | Static hand-made pages or hand-copied tables that go stale | **Lightweight data-driven views** derived from one truth (syncing public data by script where available) | Heavy custom 3D engines while the underlying content stays thin or unclear |

## 4. Visual Channels, Semantic Zoom & Clean Scaling

- **Visual channel pairing (Bertin / Munzner)**: Reserve **position** for the strongest stable axis with fixed order (growth changes size, not coordinates); use **containment/layers** for part-of grouping and **lines/arcs** for cross-group causal, prerequisite, or time links; map **ordered properties** (difficulty, completion, size) to ordered channels (lightness, empty-to-filled, area/length, progress rings) and **unordered categories** (role, kind, record type) to unordered channels (hue, shape), keeping hue orthogonal to position when possible.
- **Discrete semantic zoom**: Adapt what a region shows as space grows rather than scaling the same text box—compact marks/density -> key landmark names -> readable sub-groups and item names -> ordered cards with summaries and foldable beginner steps.
- **Scale locally, keep reader surfaces clean (Simon)**: Keep each visible level scannable and subdivide heavy branches internally; separate stable backbone from fast-changing catalogs (with inclusion/retirement rules); structure large sets so additions need only a lightweight index and local neighborhood while separate checks enforce global consistency; use only standard real-world names on reader views (zero internal codes like `R1`/`Step 0` or developer change notes).

## 5. Companion Handoffs, Reference Patterns & Pre-Delivery Checks

Hand specialized work to **research** (landscape, product surveys, freshness), **frontend design and engineering** (tokens, accessible components, responsive builds, live browser audits), **writing and editing** (plain prose), and **independent review** (blind coverage/weak-copy checks). Start from **one real slice** (real counts, real links, one real reading path) before scaling out.

| Reference pattern | What to borrow | Where it stops |
|---|---|---|
| **Exploded technical/anatomical drawings** | Whole + axis-aligned disassembly showing parts and joints | Needs stable parts and real connecting interfaces |
| **Explorable explanations & multi-angle data stories** | Same items across angle shifts + quiet narrative beside live controls | Stop when motion or mark density hurts reading |
| **Micro/Macro zoomable maps (Tufte / Shneiderman)** | Overall shape from real density; progressive labels on zoom | Never cram dense prose into tiny cells or jump coordinates |
| **Annotated essays (Tufte sidenotes / Gwern)** | Continuous plain prose with inline definitions and linked item cards | Does not replace a spatial overview when whole-system shape is the main question |

Before calling a design ready, check: (1) external leverage and prior art checked—no hand-maintained weak copies; (2) prose used where prose beats diagrams, and every view projects the same underlying items with two-way links; (3) spatial continuity holds across zoom and angle shifts; (4) active visual channels carry distinct signals without duplicates; (5) clean views come from folding detail, not deleting density or learning steps; (6) reader labels use real-world terms only; and (7) 10x growth works locally with honest links to primary external authorities at scope edges.
