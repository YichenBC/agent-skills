---
name: research-engineering-taste
description: First-principles research and engineering taste distilled around Musk's Raptor 1->3 simplification philosophy. Activate when selecting research topics, positioning papers vs technical reports, designing architectures or training/post-training algorithms, pruning complexity, diagnosing failed experiments, building datasets or benchmarks, or structuring paper narratives and project deliverables.
---

# Research & Engineering Taste (v1.0)

> A living, distilled playbook of first-principles research and engineering judgment. Built to be pure-text, portable, and iteratively refined over real projects.

## 1. Core Operating Philosophy: Raptor 1 -> 3 Simplification

Research and engineering share one aesthetic—**SpaceX Raptor 1 -> Raptor 3 evolution**:

1. **Build a trustworthy, comprehensive evaluation first.** Never optimize blind.
2. **Raptor 1 (Prove Capability):** Get the core performance and capability clearly working on the trusted eval. Temporary scaffolding is acceptable only while validating the mechanism.
3. **Raptor 3 (Ruthless Simplification):** Once Raptor 1 hits strong performance, aggressively strip external plumbing, bolted-on patches, and redundant modules—internalizing the design cleanly from first principles. Simplifying from Raptor 1 to Raptor 3 reliably improves systems efficiency (latency, memory, real-time throughput) and often nudges core capability *higher* by removing friction.
4. **Watch out for Technical Debt ("技术税"):** Treat "quick and easy" workarounds case-by-case—ask whether a shortcut is truly reversible scaffolding or compounding technical debt that will poison later iterations.

---

## 2. Topic Selection & Strategic Positioning

Always distinguish **Research Paper** vs **Technical Report** upfront, then pass the pre-commitment gate:

- **Small-Team High-ROI Paper Wedges:** Prioritize clever, lower-cost, high-leverage contributions—novel architectures or algorithms, post-training algorithms, high-value datasets, or rigorous evaluation benchmarks.
- **Survey-First 2x2 Gate:** Before committing compute or months of work, survey the landscape to verify **both**:
  1. *Novelty / Unsolvedness:* Has anyone actually solved it? Is the problem still fresh and open?
  2. *Tractability / Feasibility:* Is there a clear, realistic path to strong results?
  A great paper requires **both** to be high.
- **The 15°–30° Offset Rule (Surviving Big-Lab Scaling):** Just like startups competing alongside tech giants, position **15°–30° off the main scaling axis** of frontier labs. Never fight foundation-model scaling head-on; instead, **ride and leverage foundation AI** to solve orthogonal capabilities that raw pretraining scale alone will not absorb.

---

## 3. Method Elegance, Innovation & Pragmatic Pruning

- **Problem-Driven Innovation (Never "Native for Native's Sake"):** Absorb proven engineering/systems building blocks for orthogonal bottlenecks (e.g., strong compression codecs or foundation backbones). Concentrate original innovation on the principled mechanism that solves the core bottleneck.
- **Zero Heuristics / Zero Hand-Crafted Patches / Zero Overfitting:** Do not chase benchmark numbers with hand-tuned halos, magic thresholds, post-hoc masking hacks, or dataset/camera/asset memorization.
- **Complexity vs. Gain Pruning Rule (Context-Aware):**
  - A multi-module or multi-loss design (Option A) is justified **only** when every component is empirically proven necessary via ablation, components compose synergistically, and the design has clear theoretical grounding.
  - **1–2 Point Cut (Research):** If a complex Option A only beats a radically simpler Option B by **1–2 points**, treat Option A as under-optimized bloat and choose Option B.
  - **Research vs. Expert/Production Split:** In narrow production or domain-expert tasks, heavier pragmatic pipelines (Option A) can be the right call when real-world reliability demands it. In research papers, bias strongly toward clean minimal mechanisms.

---

## 4. Failure Diagnosis & Iteration Order (`1 -> 3 -> Iterate`)

When an experiment falls well short of its ceiling, follow this strict order:

1. **Step 1 — Diagnose the True Root Cause First:** Isolate data pipeline, representation alignment, conditioning geometry, optimization dynamics, and ceiling gaps from first principles.
2. **Step 3 — Reframe or Pivot the Paradigm if Capped:** If root-cause analysis proves the current formulation hits a structural wall, cleanly pivot/reframe the paradigm instead of stacking patches.
3. **Iterate:** Re-run on the fast trusted eval loop.
- **Anti-Pattern:** Do **not** prematurely jump to swapping in a heavier foundation backbone (Step 2) to mask an architectural or mechanistic flaw. Validate the mechanism on a fast backbone first; scale the backbone only once the mechanism is proven or genuinely bottlenecked by backbone capacity.

---

## 5. Gold-Standard Benchmark & Dataset Triad

A dataset or benchmark that defines a field and accelerates research must satisfy all three:

1. **Comprehensive Dimensions (维度全面):** Cover every failure mode that actually matters (identity, geometry/pose, tail performance, long-horizon consistency, OOD/unseen generalization, systems cost)—never hide behind one narrow average.
2. **Trustworthy (可信):**
   - Anchor every score against matched **Oracle / VAE ceilings**.
   - Enforce strict train/unseen isolation and anti-cheat provenance checks.
   - Run exhaustive instance-by-instance sweeps (no cherry-picking) and inspect **P5 / Worst-K failure contact sheets** visually alongside pre-committed hard pass thresholds.
3. **Low Cost & Fast Turnaround (评测成本低、周期短):** Pre-cache galleries/fixtures and parallelize evaluation so full-suite sweeps run in minutes, not hours—fast eval is what makes rapid Raptor 1 -> 3 iteration possible.

---

## 6. Storytelling Taxonomy: Paper vs. Analysis vs. Technical Report

Match the narrative structure to the true nature of the work:

- **Method / Problem-Solving Paper Narrative Arc:**
  1. **Macro Picture:** Situate the reader clearly in the broader landscape.
  2. **Current Progress & Limitations:** Show honestly where SOTA stands and where it breaks.
  3. **Burning Question:** Crystallize the single sharpest unsolved question.
  4. **Our Solution & Innovations:** State precisely what problem it solves, how the mechanism works, and what is genuinely new.
  5. **Resulting Effect:** Prove the payoff cleanly through ablations, comparisons, and visuals.
- **Analysis Paper Narrative Arc:** Center on uncovering, isolating, and rigorously explaining a non-obvious empirical phenomenon, scaling behavior, or failure law.
- **Technical Report / System Release Narrative Arc:** System-oriented and end-to-end complete—even if centered on a single base model or a full Agent Harness, completeness spans **data + evaluation + algorithms + systems engineering**. Its goal is often not solving one isolated academic question, but pushing frontier metrics and driving real technology toward production deployment.

---

## 7. Definition of Done ("Shipped" Dual Bar)

A project or milestone is genuinely complete only when **both** pillars stand strong:

1. **Fancy Demo:** An unmistakable, visually compelling demo/video/product experience that makes the value immediately felt without explanation.
2. **Clean, Strong Quantitative Comparison Tables:** Undeniable numbers against strong baselines and matched ceilings, with transparent tail metrics and zero hand-waving.

---

## Maintenance & Evolution

- Append new first-principles lessons, anti-patterns, and domain heuristics as distilled from future projects.
- Keep this file self-contained, free of local paths or credentials, and ready for direct GitHub versioning and sharing.
