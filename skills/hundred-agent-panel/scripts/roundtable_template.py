"""
Reusable `run_workflow` skeleton for `hundred-agent-panel` v3 Multi-Round Stateful Deliberation
(Mode D: Deep Roundtable Debate, or Mode F: Debate-then-Falsify Hybrid).

Uses Antigravity `run_workflow` persistent stateful agents (`a = agent(...)`, then `await a(prompt, schema)`),
so every participant retains memory across 12–30+ rounds, directly challenges peers by ID, mutates proposals,
and tracks stance shifts—with per-round live JSONL checkpointing and optional Phase 2 blind falsification.
"""

import json
from collections import Counter
from pathlib import Path

# === CONFIGURE PER RUN ===
OUT_DIR = Path(".")  # Replace with absolute <artifactDir>/scratch path
LIVE_JSONL = OUT_DIR / "roundtable_live.jsonl"
OUT_JSON = OUT_DIR / "roundtable_results.json"
EVIDENCE_LEDGER_PATH = OUT_DIR / "evidence_ledger.json"

TOPIC_BRIEF = """
<Define the central thesis, tensions, and boundaries. Include verified facts & explicit unknowns.>
""".strip()

# 8–12 sharply orthogonal persistent personas
PARTICIPANTS = [
    ("A01", "Post-AI Supply & Distribution Thinker (Feng Ji lens)", "Focus on attention windows, public ritual vs. private on-demand, and RecSys+GenModel bypassing creators."),
    ("A02", "Commercial & 3S VC Skeptic (Zhu Xiaohu lens)", "Focus on Big-Tech Free Test, unit economics, zero-ad retention, and real value capture."),
    ("A03", "Mainstream Lazy User", "Hates setup, hates tinkering, subscription-fatigued; opens TikTok/YouTube/Xiaohongshu to relax or get quick answers."),
    ("A04", "Mid-Tier UGC Creator", "Burnt out by algorithm whims, copycats, and AI scraping; cares about distribution fairness, credit, and real income."),
    ("A05", "RecSys + GenModel Platform PM", "Builds recommendation + instant generation pipelines at a tech giant; actively tries to absorb or bypass third-party UGC."),
    ("A06", "Technical Product Founder (Hu Yuanming + Zhang Tao lens)", "Cares about 6-month model spillover, verifiable software loops, and small-team leverage."),
]

# Configure total rounds (12–30) and structured debate arcs
ARCS = [
    (1, 4, "Arc 1 — First-Principles Clash", "Expose core tensions, kill shallow myths, identify what cannot be bypassed by instant AI generation."),
    (5, 8, "Arc 2 — Concrete Product Form Invention", "Ban buzzwords. Propose concrete wide-carrier product forms with exact 10-second UX hook, attention-window capture, and creator/distribution loop."),
    (9, 12, "Arc 3 — Ruthless Attack, Defense & Mutation", "Try to kill every active proposal via Big-Tech Free Test, lazy-user churn, and RecSys+GenModel bypass. Proponents must mutate or concede."),
    (13, 16, "Arc 4 — Endgame Convergence & Stance-Shift Audit", "Lock surviving 3–4 concrete product forms, record irreducible deadlocks, and declare how your stance shifted since Round 1."),
]

# Optional Stage 2 (Mode F): Set to 32–68 fresh uncontaminated personas to blind-test the debated product forms
BLIND_FALSIFIERS = [
    # ("B01", "Segment", "Persona description"),
]

# === SCHEMAS ===
TURN_SCHEMA = {
    "type": "object",
    "properties": {
        "agent_id": {"type": "string"},
        "move_type": {
            "type": "string",
            "enum": [
                "challenge",
                "mutate_proposal",
                "concede_and_update",
                "propose_concrete_form",
                "inject_real_constraint",
            ],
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

MODERATOR_SCHEMA = {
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

BLIND_SCHEMA = {
    "type": "object",
    "properties": {
        "persona_id": {"type": "string"},
        "segment": {"type": "string"},
        "top_pick_id": {"type": "string"},
        "reject_as_gimmick_id": {"type": "string"},
        "would_actually_use_weekly": {"type": "boolean"},
        "would_pay_or_share": {"type": "string"},
        "honest_reaction": {"type": "string"},
        "fatal_turnoff": {"type": "string"},
    },
    "required": [
        "persona_id",
        "segment",
        "top_pick_id",
        "reject_as_gimmick_id",
        "would_actually_use_weekly",
        "would_pay_or_share",
        "honest_reaction",
        "fatal_turnoff",
    ],
}


def load_evidence() -> str:
    if EVIDENCE_LEDGER_PATH.exists():
        return EVIDENCE_LEDGER_PATH.read_text(encoding="utf-8")[:12000]
    return "No Phase 0 web evidence ledger supplied. Explicitly mark unverified facts as UNKNOWN."


def append_checkpoint(record: dict) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with LIVE_JSONL.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def get_arc(round_num: int):
    for start_r, end_r, name, goal in ARCS:
        if start_r <= round_num <= end_r:
            return name, goal
    return ARCS[-1][2], ARCS[-1][3]


async def safe_turn(agent_handle, prompt: str, schema: dict, agent_id: str, round_num: int):
    for attempt in range(2):
        try:
            return await agent_handle(prompt, schema)
        except Exception as exc:
            if attempt == 1:
                return {"_error": str(exc), "agent_id": agent_id, "round": round_num}
    return {"_error": "unknown", "agent_id": agent_id, "round": round_num}


async def run():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if LIVE_JSONL.exists():
        LIVE_JSONL.unlink()

    evidence = load_evidence()
    total_rounds = max(end_r for _, end_r, _, _ in ARCS)
    roster_text = "\n".join(f"- {aid}: {title} — {lens}" for aid, title, lens in PARTICIPANTS)

    # Create persistent stateful agent handles (retain full memory across all rounds!)
    handles = {}
    for aid, title, lens in PARTICIPANTS:
        standing_prompt = (
            f"You are {aid} ({title}) in a live multi-round product & strategy roundtable.\n"
            f"Your sharp perspective: {lens}\n\n"
            f"Roster in the room:\n{roster_text}\n\n"
            f"Topic Brief:\n{TOPIC_BRIEF}\n\n"
            f"Grounded Evidence Ledger:\n{evidence}\n\n"
            f"STRICT RULES:\n"
            f"1. Every round, directly reference and rebut, build on, or cross-examine at least 1 named peer (`target_agent_ids`).\n"
            f"2. NEVER repeat your previous speech or give polite filler. Advance the debate with concrete product flows, counter-examples, or explicit concessions.\n"
            f"3. Speak in crisp, plain Chinese (no empty buzzwords). Call `finish` with strict JSON only (no other tools)."
        )
        handles[aid] = agent(standing_prompt, schema=TURN_SCHEMA, role=f"{aid} {title[:26]}", type_name="research", model="flash")

    moderator = agent(
        f"You are the ruthless Roundtable Moderator & Synthesizer.\n"
        f"Roster:\n{roster_text}\n\nTopic Brief:\n{TOPIC_BRIEF}\n\n"
        f"Your job after each round: (1) capture the sharpest real clash, (2) kill vague/circular ideas, "
        f"(3) maintain a crisp live board of 3–6 concrete active product proposals with their biggest vulnerabilities, "
        f"(4) record irreducible deadlocks, and (5) issue a sharp, specific directive for the next round so nobody repeats themselves.\n"
        f"Respond in crisp Chinese. Call `finish` with strict JSON only (no other tools).",
        schema=MODERATOR_SCHEMA,
        role="Roundtable Moderator",
        type_name="research",
        model="flash",
    )

    all_rounds = []
    last_round_digest = "Round 1 opening — no prior speeches yet. Put your sharpest thesis and strongest warning on the table."
    last_mod_board = "No active proposals yet."

    for r in range(1, total_rounds + 1):
        arc_name, arc_goal = get_arc(r)
        phase(f"Round {r}/{total_rounds} — {arc_name}")

        turn_prompt = (
            f"=== ROUND {r}/{total_rounds} ({arc_name}) ===\n"
            f"Arc Goal: {arc_goal}\n\n"
            f"Moderator's Live Board:\n{last_mod_board}\n\n"
            f"Speeches from Previous Round:\n{last_round_digest}\n\n"
            f"Deliver your Round {r} intervention. Name specific peers in `target_agent_ids`, avoid repeating earlier points, "
            f"and set `stance_changed=true` whenever a peer's argument genuinely shifted or refined your view."
        )

        speeches = await parallel(
            PARTICIPANTS,
            lambda p: safe_turn(handles[p[0]], turn_prompt, TURN_SCHEMA, p[0], r),
        )
        speeches_ok = [s for s in speeches if "_error" not in s]

        compact_speeches = "\n".join(
            f"- [{s['agent_id']} | {s['move_type']} -> {','.join(s.get('target_agent_ids', []))} | shifted={s.get('stance_changed')}]: "
            f"{s['core_argument']} | Mechanism: {s['concrete_product_or_mechanism']} | Q: {s['open_question_for_room']}"
            for s in speeches_ok
        )

        mod_prompt = (
            f"Synthesize Round {r}/{total_rounds} ({arc_name}).\n"
            f"Arc Goal: {arc_goal}\n\n"
            f"Round {r} Speeches:\n{compact_speeches}\n\n"
            f"Update the active product proposals board, prune weak/redundant ideas, and give a sharp directive for Round {r + 1}."
        )
        mod_out = await safe_turn(moderator, mod_prompt, MODERATOR_SCHEMA, "MODERATOR", r)

        round_record = {
            "round": r,
            "arc": arc_name,
            "speeches": speeches,
            "moderator": mod_out,
        }
        all_rounds.append(round_record)
        append_checkpoint(round_record)

        shifted = [s["agent_id"] for s in speeches_ok if s.get("stance_changed")]
        log(f"Round {r}: {len(speeches_ok)}/{len(PARTICIPANTS)} ok | stance_shifts={shifted}")

        last_round_digest = compact_speeches[:10000]
        if "_error" not in mod_out:
            props_lines = "\n".join(
                f"  - [{p['proposal_id']}] {p['name']}: {p['core_mechanism']} (Weakness: {p['main_vulnerability']})"
                for p in mod_out.get("active_product_proposals", [])
            )
            last_mod_board = (
                f"Key Clash: {mod_out.get('key_clash_this_round', '')}\n"
                f"Killed/Weakened: {'; '.join(mod_out.get('ideas_killed_or_weakened', []))}\n"
                f"Active Proposals:\n{props_lines}\n"
                f"Deadlocks: {'; '.join(mod_out.get('irreducible_deadlocks', []))}\n"
                f"Directive for Round {r + 1}: {mod_out.get('next_round_directive', '')}"
            )

    # Release persistent roundtable handles
    for h in list(handles.values()):
        del h
    del moderator

    blind_results = []
    blind_tally = {}
    if BLIND_FALSIFIERS and all_rounds and "_error" not in all_rounds[-1]["moderator"]:
        phase("Stage 2: Blind Cold-User Falsification")
        final_proposals = all_rounds[-1]["moderator"].get("active_product_proposals", [])
        catalog = "\n".join(
            f"- `{p['proposal_id']}` ({p['name']}): {p['core_mechanism']}"
            for p in final_proposals
        ) + "\n- `null_hypothesis`: 都不需要，我继续用现有的抖音/小红书/ChatGPT/微信就够了。"
        valid_ids = [p["proposal_id"] for p in final_proposals] + ["null_hypothesis"]

        for i in range(0, len(BLIND_FALSIFIERS), 16):
            wave = BLIND_FALSIFIERS[i : i + 16]
            res = await parallel(
                wave,
                lambda b: agent(
                    f"Embody cold user {b[0]} ({b[1]}): {b[2]}.\n"
                    f"You have NOT seen any debate. Judge these product ideas purely from your real daily habits:\n{catalog}\n"
                    f"Valid IDs: {', '.join(valid_ids)}. Be brutally honest in Chinese. Call `finish` with strict JSON only.",
                    schema=BLIND_SCHEMA,
                    role=f"Blind {b[0]} ({b[1]})",
                    type_name="research",
                    model="flash",
                ),
            )
            blind_results.extend(res)
        blind_tally = dict(Counter(r.get("top_pick_id", "null_hypothesis") for r in blind_results))
        append_checkpoint({"stage": "blind_falsification", "tally": blind_tally, "results": blind_results})

    payload = {
        "total_rounds": total_rounds,
        "participants": PARTICIPANTS,
        "rounds": all_rounds,
        "blind_tally": blind_tally,
        "blind_results": blind_results,
    }
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"rounds_completed": len(all_rounds), "blind_tally": blind_tally}, ensure_ascii=False))


await run()
