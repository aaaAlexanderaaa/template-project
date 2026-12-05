---
name: problem-framing
description: Turn a vague, broad, or negative request into a clear goal, boundary, constraints, direction, and phased plan before building—using prior-art product surveys, bounded experience-guided exploration with generalizing summaries, and clear separation of sequencing from real conflicts.
---

# Problem Framing

Use this skill before designing or coding whenever a request starts broad or vague (for example, "build a roadmap for X"), when the owner is unsure what they want, when feedback is mainly negative ("this feels wrong"), or when everything sounds equally important ("I want all of them"). It is self-contained and works in any repository.

## 1. Translate Loose Ideas Into Four Plain Answers and a Phased Plan

Do not guess a spec and start coding, and do not push blank essay questions back to the owner. Make four things concrete first:

1. **Goal**: What concrete result should the user walk away with, and what kind of job is this (learning a subject, making a recurring decision, running a daily tool, or exploring data)?
2. **Boundary**: Who is it for, what sits in scope, and what do we explicitly refuse to build?
3. **Constraints**: What real limits hold (time and upkeep budget, data sources, offline or hosting needs, risk lines, target devices)?
4. **Direction**: Relative to strong existing options outside, what is our real differentiation, and which external tools, public datasets, or authorities will we reuse or link directly?

Split the work into three buckets so action starts cleanly: **do now without blocking** (research, product checks, small proof slice), **owner decisions needed** (only genuine direction forks with plain outcomes), and **parked for later** (worth remembering, out of version 1, with clean seams left open).

## 2. Look Outside First: Most Needs Already Have Solutions

1. **Check whether an existing solution already works**: Most needs have already been raised and solved or worked around elsewhere. If a mature product, open-source tool, or public reference already solves the need well, recommend using it directly—saving 100% of build and upkeep cost.
2. **Survey real products across diverse kinds**: When building is still warranted, map real user questions and inspect strong existing products across **open-source, commercial, mainstream, and niche** examples. Reverse-engineer how each defines user needs, chooses its positioning, and builds its edge; then settle what we borrow versus where we differentiate without leaving obvious weak spots.

## 3. Explore Broadly Before Converging (Unclear or Negative Feedback)

Models rush to converge—tweaking one detail at a time around a rejected draft or asking "tell me what you want." That traps the owner in aimless tweaks with zero sense of direction.

Run **experience-guided coarse-to-fine exploration** instead, sizing sample count and rounds to the complexity of the problem:

1. **Sample distinct directions using proven experience**: Draw a small, contrasting set of directions from mature industry practices, real products, or proven design/workflow patterns (not limited to formal standards), shown in realistic components or scenarios (visually rendered whenever UI or layout is involved)—never near-duplicates of the rejected draft.
2. **Ask for fast judgment**: Let the owner mark what **works**, what **does not work**, and what is **close but missing X**. Exclusion is far easier than inventing from a blank page.
3. **State a stronger summary aloud after each round**: Write one clear rule explaining *why* the kept options work and the rejected ones fail, so the owner sees rising certainty rather than guesswork.
4. **Zoom into the surviving region and repeat**: Sample narrower variations inside the kept direction and sharpen the summary until clear direction settles.

If talk still stalls, anchor on **one concrete real-life moment** (*what just happened before you opened this, and what do you want in hand afterward?*) or ship **one cheap real-data slice** with stated assumptions so the owner can react to something tangible.

## 4. When the Owner Says "I Want All of Them"

Separate two different situations instead of forcing arbitrary cuts or blindly building everything:

1. **Coexisting goals with large scope (sequencing)** -> Keep the vision, but ship one highest-leverage **first working slice** now, use mature external tools as stand-ins for the rest meanwhile, and park later phases with clean interfaces.
2. **Directly competing goals in UX or architecture (real conflict)** -> Show the concrete clash plainly (such as zero-upkeep offline vs. live feeds, or a calm beginner overview vs. dense specialist controls on the first screen) and ask which owns the **default primary experience** while the other moves to on-demand disclosure, a secondary angle, or a separate tool.
3. **Show the real upkeep bill**: Put concrete ongoing maintenance cost (data sources, update frequency, delay to first usable result) beside extra scope so trade-offs become obvious.

## 5. Pre-Build Boundary Check & Clean Handoff

Once Goal, Boundary, Constraints, Direction, and Phase 1 are settled:

- For small or single-module tasks, move straight to implementation.
- For complex or multi-module features, check state transitions, failure recovery, data constraints, and observable completion signals before coding. Settle standard engineering details directly, and ask the owner only about open business or product trade-offs—one plain trade-off sentence and a recommended default per open question, matching the count to actual uncertainty.

Then hand off specialized execution to **research**, **information architecture**, **frontend design and engineering**, or **independent review**.

Before leaving framing for build, verify: (1) an unfamiliar reader can tell what is in and out from the four answers; (2) existing solutions were checked before proposing to build; (3) unclear or negative feedback used contrasting experience-backed samples plus explicit generalizing summaries rather than blind tweaks; (4) "want all" separated sequencing from real conflicts with one clear Phase 1 loop; and (5) remaining owner questions are genuine product trade-offs only.
