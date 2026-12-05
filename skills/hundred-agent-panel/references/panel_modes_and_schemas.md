# Panel Modes, Persona Guardrails & JSON Schemas

## 1. Independent Polling Modes (v2 — Anti-Groupthink Quantitative Falsification)

### Mode A: Open-World Demand Discovery (Zero Presets)
- **Goal**: Escape founder/tech-bubble blinders and inductively surface non-obvious verticals.
- **Agent Budget (100)**:
  - `Phase 0`: Parent agent runs 4–6 `search_web` queries on current big-tech moves & macro shifts (optional lightweight baseline).
  - `Phase 1`: **64 Diverse Real-World Humans** (4 waves × 16 parallel, `model="flash"`). At least 80–90% non-tech/non-research across trades, care/education, brokerage/advisory, non-tech operations, and real-life high-friction situations. **Prompt MUST NOT pitch a product**—ask only ethnographic questions about their messiest weekly failure, current broken workaround, real dollar/reputation loss, Day-1 wish, honest WTP, and exact hangout communities.
  - `Phase 2`: **11 Inductive Pattern Miners** (distinct lenses: High-ROI loss prevention, Dirty-hands mobile/voice, High-retention repeat clients, Dispute/evidence chains, Broken legacy SaaS, Big-tech blindspots, Zero-OAuth Day-1, Viral artifacts, High-frequency retention, Shift handoff, Cross-border) + **1 Cluster Consolidator** producing exactly **6 non-overlapping emergent opportunities**.
  - `Phase 3`: **12 Commercial, Incumbent & GTM Reality Assassins** (must name real incumbents like ServiceTitan, Jobber, HoneyBook, SimplePractice, etc., check compliance/HIPAA/CASA, data-entry friction, CAC, and small-team deliverability).
  - `Phase 4`: **12 Senior Judges** (4 Vertical Product VPs × 4 VCs × 4 Bootstrapped/Overseas Founders) scoring all 6, applying the 4-Pillar Expert Constitution (including Founder-Fit warning!), and outputting a 7-day real-human pre-pay test.

### Mode B: Multi-Direction Arena (5–12 Candidates)
- **Goal**: Head-to-head ranking of known candidate directions.
- **Agent Budget (100)**:
  - `Phase 0`: Parent agent runs `search_web` for each candidate's real incumbents, pricing, and 2026 big-tech overlap → writes `evidence_ledger.json`.
  - `Phase 1`: **8–12 Domain Scouts** (1 per candidate, grounded in `evidence_ledger.json`).
  - `Phase 2`: **64–68 Heterogeneous Buyers** (waves of 16–20) voting `top_pick_id` (or `"none"`), `second_pick_id`, `gimmick_reject_id`, `would_pay`, `monthly_wtp_usd`, and concrete `uninstall_trigger`.
  - `Phase 3`: **10–12 Competitor Red-Team & GTM Specialists** (explicitly role-playing OpenAI/Apple/ByteDance/incumbents + unit economics + OAuth friction + viral loop).
  - `Phase 4`: **12 Senior Judges** scoring the Top 5–6 with Zhu Xiaohu's 5 veto questions, Hu Yuanming's Founder-Fit, and Zhang Tao's 6-month spillover check.

### Mode C: Single-Idea Product Space & Go/No-Go Stress Test
- **Goal**: Ruthlessly determine whether a thesis/feature has standalone product space or is merely an embedded feature / fake need.
- **Agent Budget (100)**:
  - `Phase 0`: Live web check on exact competitors, pricing, and recent native big-tech features.
  - `Phase 1`: **7 Product Shapes + 1 Mandatory `feature_only_null_hypothesis` Scout** (whose sole job is steelmanning why this is ONLY a feature).
  - `Phase 2`: **68 Skeptical Buyers** across target segments + hardcore subscription-fatigued skeptics. Must answer `standalone_vs_feature` (`must_have_standalone` | `nice_feature_inside_existing_app` | `gimmick_unnecessary`), `top_product_id` (allowing `feature_only_null_hypothesis`), psychological reaction (`genuinely_helpful` | `neutral_depends_on_accuracy` | `creepy_or_patronizing`), `would_pay_standalone`, `monthly_wtp_usd`, and `dealbreaker`.
  - `Phase 3`: **12 Product, Psychology & Business Critics** (behavioral psychology, Product-vs-Feature history, budget substitution, Day-1 cold start, retention loop, asymmetric error cost, big-tech absorption).
  - `Phase 4`: **12 Senior Judges** issuing explicit boolean `is_standalone_product_viable` (Go/No-Go), `standalone_space_score_1_to_10`, `ceiling_arr_tier` (`<$1M_hobby` | `$1M_to_$10M_indie` | `$10M_to_$100M_category` | `>$100M_venture`), `biggest_product_trap`, and `7_day_prepay_test`.

---

## 1B. Multi-Round Stateful Deliberation Modes (v3 — True Back-and-Forth Dialogue)

Use when independent voting is not enough—when you need agents to **challenge each other across 10–30+ turns, mutate ideas, expose hidden assumptions, and invent non-obvious product forms** via `run_workflow`'s persistent stateful agents (`a = agent(...)`, then `await a(turn_prompt, schema)`).

### Mode D: Deep Roundtable Debate (8–12 Persistent Agents × 12–30 Rounds)
- **Goal**: Maximum intellectual depth & product-form invention on hard open questions (e.g., UGC distribution, attention windows, business model architecture).
- **Mechanics**:
  - Create **8–12 persistent stateful agents** with sharp, orthogonal perspectives (e.g., supply-explosion/distribution thinker, VC 3S skeptic, lazy mainstream user, mid-tier UGC creator, RecSys/GenModel platform PM, indie technical founder, social/community psychologist, HCI designer) + **1 persistent Moderator/Synthesizer**.
  - Run **12–30 rounds** organized into **4 structured arcs** (e.g., *First-Principles Clash* → *Concrete Product Form Invention* → *Ruthless Attack, Defense & Mutation* → *Endgame Convergence & Stance-Shift Audit*).
  - Every agent keeps its own conversation history across all rounds and receives each round's compact public speeches + Moderator's live **Consensus / Deadlock / Active-Proposals Board**.
  - **Anti-Circular-Debate Rule**: Every turn MUST name at least one peer to rebut, build on, or cross-examine (`target_agent_ids`) and pick a concrete move (`challenge` | `mutate_proposal` | `concede_and_update` | `propose_concrete_form` | `inject_real_constraint`). Pure polite agreement is forbidden.

### Mode E: 100-Agent Breakout-to-Plenary Deliberation
- **Goal**: Combine **100-person breadth** with **genuine multi-round discussion** without 100 agents drowning each other out in one chaotic room.
- **Mechanics**:
  - `Phase 1 (Breakout Tables)`: Split 80–100 agents into **8–10 heterogeneous tables** (8–10 agents/table). Each table debates **4–6 rounds** in parallel (`parallel(tables, run_table)`), outputting 1 hardened proposal + 1 unresolved deadlock per table.
  - `Phase 2 (Plenary Debate)`: 1 representative per table + 2–4 red-team/expert leads (10–12 persistent agents) run **10–16 rounds** of plenary clash to merge, kill, and sharpen the finalists.
  - `Phase 3 (Full-100 Stance-Shift Audit)`: Present the plenary survivors back to all 100 agents to measure **Pre- vs. Post-Deliberation Stance Shift** and remaining dissent.

### Mode F: Debate-then-Falsify Hybrid (Recommended Default for Product Invention!)
- **Goal**: Prevent "smart-agent echo chambers" while still inventing deeply reasoned product forms.
- **Mechanics**:
  - `Stage 1 (Deep Roundtable, 10–12 persistent agents × 12–20 rounds)`: Agents argue, kill weak ideas, and co-design 3–5 concrete, wide-carrier product forms (with explicit 10-second UX hook, distribution loop, anti-bypass moat, and monetization).
  - `Stage 2 (Blind Cold-User Falsification, 32–68 fresh uncontaminated humans)`: Fresh personas who **never saw the debate** evaluate the invented product forms cold—plus a mandatory `null_hypothesis` option—to expose which debated ideas have real human pull vs. intellectual self-congratulation.

### Multi-Round Engineering Guardrails
1. **Sliding Context Compression**: Persistent agents keep their own memory; only feed them the *previous round's* concise speeches + the Moderator's updated board (max ~2–3k chars/round) so Round 25 stays as sharp and fast as Round 2.
2. **Per-Round Live Checkpointing**: Flush every completed round to `<artifactDir>/scratch/<run>_live.jsonl` immediately after each round finishes so long 20–30 round sessions never lose progress on interruption.
3. **Single-Turn Error Tolerance**: Wrap each persistent turn `await a(prompt, schema)` in a `safe_turn(...)` helper; if one agent times out on Round 9, log it and continue the roundtable without cancelling the whole workflow.
4. **Explicit Stance-Shift Logging**: Track `stance_changed: bool` and `stance_shift_note: string` on every turn so the final report shows *how* and *why* ideas evolved—not just a static leaderboard.

---

## 2. Persona Diversity & Anti-Bias Checklist

Before launching Phase 2, verify your buyer/human pool passes all 5 checks:
1. **Skeptic Quota (≥ 15%)**: Include users who already pay \$20/mo for ChatGPT/Claude, hate extra subscriptions, refuse broad OAuth/privacy grants, or prefer native Apple/Google tools.
2. **Real Payer Split**: Distinguish `self_personal` (low WTP, high churn) vs `business_or_boss` (ROI-driven, higher WTP, lower churn) vs `would_not_pay`.
3. **Zero Leading Jargon**: Never describe a feature with flattering hype ("revolutionary AI"). Describe exact user actions, wait times, permissions required, and failure cases.
4. **Explicit Null Option**: Never force a user to pick a winner if none beats their current habit.
5. **Founder-Fit Separation**: Keep *objective market score* separate from *founder-fit score* so you clearly see "great market, wrong founder" vs "great market, ideal founder".

---

## 3. Recommended Judge Schema (v2 Standard)

```python
JUDGE_V2_SCHEMA = {
    "type": "object",
    "properties": {
        "judge_id": {"type": "string"},
        "judge_role": {"type": "string"},
        "judge_pillar": {"type": "string"},
        "scores": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "candidate_id": {"type": "string"},
                    "score_1_to_10": {"type": "integer"},
                },
                "required": ["candidate_id", "score_1_to_10"],
            },
        },
        "go_standalone": {"type": "boolean"},
        "rank_1_id": {"type": "string"},
        "rank_2_id": {"type": "string"},
        "zhu_big_tech_free_test_pass": {"type": "boolean"},
        "zhang_6m_model_spillover": {
            "type": "string",
            "enum": ["appreciates_with_better_models", "neutral", "eaten_by_better_models"],
        },
        "hu_founder_fit_1_to_10": {"type": "integer"},
        "ceiling_arr_tier": {
            "type": "string",
            "enum": ["<$1M_hobby", "$1M_to_$10M_indie", "$10M_to_$100M_vertical", ">$100M_category"],
        },
        "sharpest_kill_shot": {"type": "string"},
        "critical_evidence_gap": {"type": "string"},
        "seven_day_real_world_test": {"type": "string"},
    },
    "required": [
        "judge_id",
        "judge_role",
        "judge_pillar",
        "scores",
        "go_standalone",
        "rank_1_id",
        "rank_2_id",
        "zhu_big_tech_free_test_pass",
        "zhang_6m_model_spillover",
        "hu_founder_fit_1_to_10",
        "ceiling_arr_tier",
        "sharpest_kill_shot",
        "critical_evidence_gap",
        "seven_day_real_world_test",
    ],
}
```

---

## 4. Recommended Multi-Round Deliberation Schemas (v3 Standard)

```python
ROUNDTABLE_TURN_SCHEMA = {
    "type": "object",
    "properties": {
        "agent_id": {"type": "string"},
        "move_type": {
            "type": "string",
            "enum": ["challenge", "mutate_proposal", "concede_and_update", "propose_concrete_form", "inject_real_constraint"],
        },
        "target_agent_ids": {"type": "array", "items": {"type": "string"}},
        "core_argument": {"type": "string"},
        "concrete_product_or_mechanism": {"type": "string"},
        "open_question_for_room": {"type": "string"},
        "stance_changed": {"type": "boolean"},
        "stance_shift_note": {"type": "string"},
    },
    "required": [
        "agent_id",
        "move_type",
        "target_agent_ids",
        "core_argument",
        "concrete_product_or_mechanism",
        "open_question_for_room",
        "stance_changed",
        "stance_shift_note",
    ],
}

MODERATOR_SYNTHESIS_SCHEMA = {
    "type": "object",
    "properties": {
        "round_number": {"type": "integer"},
        "key_clash_this_round": {"type": "string"},
        "ideas_killed_or_weakened": {"type": "array", "items": {"type": "string"}},
        "active_product_proposals": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "proposal_id": {"type": "string"},
                    "name": {"type": "string"},
                    "core_mechanism": {"type": "string"},
                    "main_vulnerability": {"type": "string"},
                },
                "required": ["proposal_id", "name", "core_mechanism", "main_vulnerability"],
            },
        },
        "irreducible_deadlocks": {"type": "array", "items": {"type": "string"}},
        "next_round_directive": {"type": "string"},
    },
    "required": [
        "round_number",
        "key_clash_this_round",
        "ideas_killed_or_weakened",
        "active_product_proposals",
        "irreducible_deadlocks",
        "next_round_directive",
    ],
}
```
