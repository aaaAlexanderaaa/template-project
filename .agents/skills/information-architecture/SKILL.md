---
name: information-architecture
description: Design clear, scalable structures and exploded-view layouts for complex knowledge bases, multi-angle data explorations, and large documentation systems—balancing whole-system overview with readable detail without falling into flat lists or visual clutter.
---

# Information Architecture & Exploded-View Design

Use this skill when organizing a complex knowledge base, a multi-angle data exploration, a large documentation set, or an information-dense product where flat lists, generic card grids, or disconnected pages hide how the parts fit together. It is self-contained and works in any repository.

## 1. Role & Division of Work

This skill decides **how a complex body of information is structured, shown from different reader angles, laid out in space, paced for different starting levels, and kept workable as it grows**. Split responsibilities cleanly across specialized skills instead of packing every job into one place:

- Need primary-source discovery, counter-arguments, or freshness checks? Hand that work to **research**.
- Need color tokens, accessible interactive components, responsive layout engineering, or live browser audits? Hand that work to **frontend design and engineering** (plus any owner aesthetic preferences).
- Need clear, natural prose editing for articles or UI copy? Hand that work to **writing and editing**.
- Need an independent check for missing topics or blind spots? Hand that work to **independent review**.

Adapt the structure to what the reader actually needs rather than forcing every subject into one fixed layout.

---

## 2. Target State: Five Things a Good "Exploded View" Lets a Reader Do

Think of a mechanical exploded drawing: put together, it shows the whole machine; pulled apart along a clear axis, it shows each sub-assembly, part, and connection without losing where each piece sits. A complex information system reaches this target state when a reader can do five concrete things, regardless of the specific layout:

1. **Grasp the whole shape in 30 seconds**: Without clicking, a first-time reader sees the major areas, how big or dense each area really is, and how areas relate in space (such as foundation to application, theory to engineering, or upstream to downstream). Do not hide real size behind equal-sized empty boxes or small corner counts.
2. **Open along a clear axis without losing your place**: Drilling into a region or pulling layers apart along a meaningful axis (hierarchy, prerequisite/cause, time, or role) shows how smaller parts make up larger ones and how cross-area links connect—while keeping the reader's position in the whole map visible.
3. **Read any item clearly, at your own pace, with honest limits**: Opening an item gives plain explanation without stacking unexplained jargon in one paragraph. Readers with less background can open prerequisite steps; experienced readers can fold them and move straight to core points. At the edge of the system's scope, stop cleanly and link readers to primary external authorities instead of rewriting textbooks.
4. **Switch angles on the same items, not jump to unrelated pages**: Changing perspective on the same underlying data (structure, questions, timeline, comparison) keeps item names, core visual markers, and any item the reader is tracking consistent, so it is obvious they are viewing the same set of things from another side.
5. **Grow 10x without breaking layout or upkeep**: Growing from dozens to hundreds or thousands of items works through local additions, splitting heavy sections internally, and adapting detail to available space—without shuffling existing positions or forcing an author to read the entire set on every edit.

---

## 3. Staying in Balance: Too Shallow vs. Just Right vs. Over-Engineered

Use this table to keep designs out of the two common traps—doing too little to show structure, or overbuilding at the cost of readability and engineering effort:

| Area | Too shallow (misses the goal) | Balanced target (aim here) | Over-engineered (hurts clarity and cost) |
|---|---|---|---|
| **Zoom & opening levels** | Clicking jumps to a separate page; the reader guesses where they came from using text breadcrumbs | **2–4 clear, readable levels** (or separated layers) with smooth transition, neighboring context, or a small locator map | Free-flying 3D clouds or bouncing force-directed graphs where text blurs mid-zoom and readers lose orientation |
| **Connections & links** | Relationships are left out, leaving a flat wiki or isolated folder tree | **Summary flow at overview, exact links on focus or local view**: show main direction or cross-area weight at top, reveal specific links when selecting or zooming while dimming the rest | Putting hundreds of crossing lines on the default overview, turning the view into tangled threads |
| **Visual channels** | Boxes and text only; color repeats the same grouping already shown by position | **3–4 distinct, non-overlapping channels active per view** (e.g., position, area, hue, and lightness/fill each carrying one property) | 8–10 simultaneous encodings (colors, shapes, sizes, dashes, shadows, motion) that force readers to memorize a long legend |
| **Density & learning steps** | Compressing complex topics into empty summary boxes, or packing ten unexplained terms into one short blurb | **Real size and key landmarks at overview; foldable prerequisite steps in depth** so beginners move step by step while experienced readers go straight to core detail | Rewriting whole foundational textbooks inside the tool, or cramming hundreds of full summaries onto the top screen |
| **Engineering effort** | Static hand-made pages that break as soon as items change | **Lightweight data-driven views**: build one strong primary view plus 1–2 complementary angles generated from one source of truth | Building a custom 3D physics engine or heavy visual framework while the actual content remains hard to follow |

---

## 4. Practical Rules That Work Across Domains

### 4.1 Match the Main Form to What the Material Actually Is

Do not copy one kind of project's presentation onto a different kind of material:

- **Large sets of uniform records** (logs, reviews, events, measurements where readers look for distributions, clusters, trends, and outliers) -> Re-project the same records across coordinate views and separate layers along an attribute axis, letting readers click through to raw records while pairing short guided notes with direct controls.
- **Mixed concepts and causal knowledge networks** (technical fields or engineering domains where readers need principles, dependencies, trade-offs, and learning paths) -> Use a fixed-position spatial overview, discrete semantic zoom, on-demand local prerequisite or causal paths, and a calm reading panel with foldable beginner steps. Space carries the big picture; plain prose handles deep understanding.
- **Rules, procedures, or large documentation sets** (specs, governance, handbooks where readers look up answers and boundaries) -> Use a single-source top map, task-based entrypoints, and layered reference pages rather than forcing a graph view.

### 4.2 Visual Channel Rules (Bertin / Munzner)

Give each active visual channel one clear job so signals help each other instead of competing:

- **Position** is the strongest signal: assign it to the most meaningful stable axis and keep order fixed so new items change size rather than scrambling learned positions.
- **Containment, nesting, and separated layers** show part-of grouping; **lines and arcs** show cross-group causes, prerequisites, or change over time.
- **Ordered properties** (difficulty, completion, maturity, size) belong on ordered channels (lightness steps, empty-to-filled markers, area or length, progress rings) so readers read order immediately without checking a legend.
- **Unordered categories** (role/discipline, item kind, record type) belong on unordered channels (hue, shape). Prefer mapping color to a cross-cutting category rather than repeating what position already separates.

### 4.3 Discrete Semantic Zoom (Change Display With Available Space)

Instead of shrinking or blowing up the same text box, switch what a region displays as it gets more room:

1. **Tight space (overview)**: compact marks or density dots showing size, mix, and status at a glance.
2. **Medium space**: key landmark names alongside the remaining compact marks.
3. **Generous space (area level)**: sub-groups opened with readable item names and local links.
4. **Full focus (topic level)**: ordered cards with short summaries, prerequisite order, and foldable beginner steps.

### 4.4 Scaling Cleanly & Keeping Reader Views Clean

- **Split heavy branches internally (Simon)**: Keep each level to roughly 5–9 direct groups. When a section grows heavy, split it inside rather than crowding the top layer.
- **Separate stable backbone from fast-changing lists**: Keep lasting principles or system structure in one layer and fast-changing models, tools, or items in a linked list with clear inclusion and retirement rules.
- **Add locally, check globally**: At hundreds or thousands of items, structure files so an author can add an item by reading only a short index and its immediate neighborhood, while automated or offline checks catch duplicates, cycles, missing links, and naming conflicts across the whole set.
- **Reader-only labels and copy**: Use standard real-world names on every visible label. Keep internal codes (such as `R1` or `Step 0`), before/after change notes, and developer architecture remarks out of reader pages.

---

## 5. Proven Reference Patterns (What to Borrow & Where Each Stops)

| Reference pattern | What to borrow | Where it stops |
|---|---|---|
| **Exploded technical & anatomical drawings** | Put-together whole + pulling apart along a clear axis to show parts and how they connect | Does not fit material without stable parts or real connecting interfaces |
| **Explorable explanations & multi-angle data stories** | Same items stay recognizable across angle changes + short narrative alongside live controls | Stop when motion or mark density starts getting in the way of reading |
| **Micro/Macro zoomable maps (Tufte / Shneiderman)** | Overall shape emerges from real item density; zooming reveals progressively richer labels and records | Never squeeze dense prose into tiny overview cells or let positions jump when data changes |

---

## 6. Work From One Real Slice & Check Before Delivery

Do not design a large information system in text alone and code the entire thing in one shot. Start with **one real slice**—actual item counts, real cross-group links, and one deep concept chain—build a small working prototype, read and click through it, refine back and forth on real trade-offs, and scale out only after the structure holds up.

Before calling a design or major revision ready, run six plain checks:

1. **Position continuity**: When opening a layer or switching angles, can a reader immediately tell where they are inside the same system?
2. **Channel discipline**: Are position, area, nesting, color, lightness, shape, and lines each carrying one distinct meaning (3–4 active per view), with no wasted duplicates?
3. **Folded complexity vs. deleted content**: Does the screen look clean because detail is folded for on-demand opening, or because real volume and bridge steps were cut out?
4. **Reader-first wording**: Is every visible label a standard real-world term? Did any paragraph stack unexplained specialized terms, internal numbers, or developer notes?
5. **10x growth test**: If the item count grows 10x or a new major branch arrives, can it fit locally without breaking top-level layout or requiring full-set reads?
6. **Honest authority limits**: Where the material hits basic prerequisites or outside specialties, does it stop cleanly and link readers to the best primary external sources?
