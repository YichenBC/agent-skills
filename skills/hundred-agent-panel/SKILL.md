---
name: hundred-agent-panel
description: >-
  Run an evidence-grounded 100-agent adversarial product discovery, market space
  validation, Go/No-Go panel, OR multi-round stateful roundtable deliberation
  (10–30+ back-and-forth turns) using `run_workflow`. Combines live web evidence
  gathering (Xiao Jing dynamic industry research), mandatory null-hypothesis
  anti-bias controls, multi-round persistent agent debate with stance-shift
  tracking, ruthless commercial/incumbent red-teaming, and a 5-pillar expert
  constitution (Xiao Jing, Zhu Xiaohu, Hu Yuanming, Zhang Tao, and Feng Ji /
  Post-AI Supply & Attention-Window Distribution). Use whenever the user asks to
  run a "100-agent" / "百人评审团" simulation, multi-round agent debate,
  stress-test a startup or product idea, discover wide-carrier product forms, or
  evaluate product value and commercial space.
---

# Hundred-Agent Evidence-Grounded Panel & Multi-Round Deliberation (`hundred-agent-panel` v3)

A reusable v3 adversarial product discovery, market validation, and **multi-round stateful agent deliberation** skill. It pairs **live web evidence grounding** with two complementary engines:
1. **Independent Polling (v2 Modes A–C)** — large-sample, zero-groupthink quantitative falsification across 100 independent agents.
2. **Multi-Round Stateful Deliberation (v3 Modes D–F)** — true back-and-forth dialogue across **12–30+ rounds** using `run_workflow`'s persistent stateful agents (`a = agent(...)`, `await a(...)`), where agents directly challenge peers by name, mutate proposals, track stance shifts, and optionally verify winners against fresh blind skeptics.

## Choose the Right Mode First

See [Panel Modes & Schemas](./references/panel_modes_and_schemas.md) for exact agent budgets, anti-circular guardrails, and JSON schemas:

| Mode | Engine | When to Use | Composition |
| :--- | :--- | :--- | :--- |
| **Mode A: Open-World Discovery** | Independent Polling | Discover non-obvious demand with **zero preset scenarios** | Phase 0 Web → 64 Diverse Humans → 11 Miners + 1 Consolidator → 12 Assassins → 12 Judges |
| **Mode B: Multi-Direction Arena** | Independent Polling | Rank **5–12 known candidates** head-to-head | Phase 0 Web → 8–12 Scouts → 64–68 Buyers (with `null_hypothesis`) → 12 Red-Team → 12 Judges |
| **Mode C: Single-Idea Go/No-Go** | Independent Polling | Test whether **1 thesis/feature** has standalone product space | Phase 0 Web → 7 Shapes + 1 Null Scout → 68 Skeptics → 12 Critics → 12 Judges |
| **Mode D: Deep Roundtable Debate** | **Multi-Round Dialogue** | Invent & stress-test **non-obvious product forms** via 12–30 rounds of clash | Phase 0 Web → **8–12 Persistent Agents × 12–30 Rounds** + Active Moderator |
| **Mode E: 100-Agent Breakout → Plenary** | **Multi-Round Dialogue** | Full 100-person breadth **plus** real back-and-forth discussion | Phase 0 Web → 8–10 Breakout Tables (×4–6 rounds) → 10–12 Plenary Debate (×10–16 rounds) → Full-100 Stance Shift |
| **Mode F: Debate-then-Falsify Hybrid** | **Dialogue + Blind Poll** | **Recommended for product discovery**: debate deeply, then burst echo chambers | Stage 1: **10–12 Persistent Agents × 12–20 Rounds** → Stage 2: **32–68 Uncontaminated Blind Skeptics** |

## Mandatory 6-Step Execution Procedure

### Step 1: Lock Scope & Founder Profile
1. **Define explicit research boundaries** (Xiao Jing): core problem/tension, target buyer & payer, geography, substitutes, and industry lifecycle stage.
2. **Choose Calibration Mode**:
   - **Pure Market Mode**: Objective commercial space only.
   - **Founder-Calibrated Mode**: Incorporate founder strengths/constraints (e.g., via `notion-kb-twin` if authorized) and explicitly separate *Market Score* from *Founder-Fit Score* (Hu Yuanming).

### Step 2: Phase 0 — Live Web Evidence Ledger (No Closed-Book Guessing!)
Before running `run_workflow` on external markets:
1. Run 4–8 parallel `search_web` queries on real incumbents, exact pricing, big-tech moves, retention/distribution realities, and platform/regulatory constraints.
2. Write a dated `evidence_ledger.json` into `<artifactDir>/scratch/` marking `verified_fact` vs. `interpretation` vs. `unknowns[]`.
3. Inject the ledger into all agents so debates argue over grounded reality instead of stale memory.

### Step 3: Build the Workflow Script from Template
1. Read [Expert Frameworks](./references/expert_frameworks.md) (5-Pillar Constitution: **Xiao Jing, Zhu Xiaohu, Hu Yuanming, Zhang Tao, and Feng Ji / Yichen**) and [Panel Modes & Schemas](./references/panel_modes_and_schemas.md).
2. Copy and customize:
   - For Polling (Modes A–C): [panel_template.py](./scripts/panel_template.py)
   - For Multi-Round Deliberation (Modes D–F): [roundtable_template.py](./scripts/roundtable_template.py)
3. Enforce these **Guardrails**:
   - **Mandatory Null Hypothesis**: Always allow buyers/falsifiers to vote `null_hypothesis` ("use existing apps / feature only").
   - **Anti-Circular Debate Rule (v3)**: Every roundtable turn must name at least 1 peer (`target_agent_ids`), execute a concrete move (`challenge` / `mutate_proposal` / `concede_and_update` / `propose_concrete_form` / `inject_real_constraint`), and log `stance_changed`.
   - **Sliding Context + Per-Round Checkpointing (v3)**: Persistent agents keep their own memory; feed only the previous round's compact speeches + Moderator's live board, and append every completed round to `*_live.jsonl` immediately.
   - **5-Pillar Expert Constitution**: Include Pillar 5 (Post-AI supply explosion, attention window scarcity, public ritual vs. private on-demand, and the **RecSys + GenModel Bypass-Creator Trap**) whenever evaluating UGC, consumer, content, or Agent UX products.

### Step 4: Execute via `run_workflow`
1. Read the `run-workflow` skill if needed, verify Python syntax (`ast.parse` with top-level `await` check), then launch `run_workflow(ScriptPath=..., Description=...)` in the background.
2. Stop calling tools and wait for reactive completion notification—never poll with shell `sleep`.

### Step 5: Verify Completion & Extract Turning Points
1. Check completed rounds / `total_ok / total_planned` (and recover from `*_live.jsonl` if partially interrupted).
2. For **Modes D–F**, extract:
   - **Dialogue Turning Points** (exact rounds where an idea died, mutated, or forced a peer to change stance);
   - **Surviving Concrete Product Forms** (10-second UX hook, attention-window capture, anti-bypass moat, monetization);
   - **Irreducible Deadlocks** (where smart roles genuinely still disagree);
   - **Blind Falsification Reality Check** (Mode F: did cold humans agree with the smart roundtable?).

### Step 6: Deliver the Decision Artifact
Write a concise, plain-language Markdown artifact in `<artifactDir>/` with:
1. **Executive Headline & Verdict** (what survived, what got killed, and blind-user reality check).
2. **Debate Evolution / Turning-Point Map** (how ideas mutated across rounds + stance shifts) or **Quantified Leaderboard** (for polling modes).
3. **Surviving Concrete Product Forms** (tested against all 5 Expert Pillars, especially Zhu Xiaohu's Big-Tech Free Test, Zhang Tao's 6-Month Spillover, and Feng Ji's RecSys+GenModel Bypass Test).
4. **Evidence Traceability & Unknowns Table** (separating verified facts from simulated dialogue).
5. **7-Day Zero-Code Real-Human Falsification Test**.
