"""
Reusable `run_workflow` skeleton for the `hundred-agent-panel` skill (v2).

Copy this template into `<artifactDir>/scratch/<run_name>.py`, customize:
- `EVIDENCE_LEDGER_PATH` (created in Phase 0 via live `search_web` calls)
- `FOUNDER_PROFILE` (set to "" for Pure Market Mode, or populate for Founder-Calibrated Mode)
- `CANDIDATES`, `BUYER_PERSONAS`, `REDTEAM_ROLES`, `JUDGES`
Then execute with `run_workflow(ScriptPath=..., Description=...)`.

Note: This script uses Antigravity `run_workflow` globals (`phase`, `log`, `agent`, `parallel`, top-level `await`).
"""

import json
from collections import Counter, defaultdict
from pathlib import Path

# === CONFIGURE PER RUN ===
OUT_DIR = Path(".")  # Replace with absolute <artifactDir>/scratch path
OUT_JSON = OUT_DIR / "panel_v2_results.json"
EVIDENCE_LEDGER_PATH = OUT_DIR / "evidence_ledger.json"  # Optional Phase 0 web evidence

SCOPE_BOUNDARY = """
- Research Question: <exact decision to support>
- Market / Region: <e.g., US / Global English SMB>
- Lifecycle Stage: <Introduction / Growth / Maturity>
- Substitutes: <current broken workarounds & incumbents>
""".strip()

FOUNDER_PROFILE = """
(Optional: leave empty for Pure Market Mode, or describe founder technical edge,
domain context, distribution access, and what makes them energised vs. reluctant.)
""".strip()

# Always include a null hypothesis candidate in Mode B / C to prevent forced false positives.
CANDIDATES = [
    ("candidate_a", "Candidate A description"),
    ("candidate_b", "Candidate B description"),
    ("null_hypothesis", "【零假设对照组】不具备独立产品空间，只配做现有大厂/宿主产品里的内置小功能"),
]

BUYER_PERSONAS = [
    # Populate 64-68 diverse personas (ensure >=15% skeptics; <=15% tech unless targeting devs)
    ("U01", "Example persona description", "Segment A"),
]

REDTEAM_ROLES = [
    ("R01", "Big-Tech Free Feature Assassin (OpenAI / Apple / Google / ByteDance roadmap)"),
    ("R02", "Incumbent Vertical SaaS & Switching-Cost Analyst"),
    ("R03", "Distribution, CAC & Zero-Ad Viral Loop Analyst"),
    ("R04", "Data-Entry Friction, OAuth/CASA & Compliance Red-Line Auditor"),
    ("R05", "Day-1 Cold Start & Day-30 Retention / Churn Analyst"),
    ("R06", "Unit Economics, Pricing & Subscription Fatigue Analyst"),
    ("R07", "Behavioral Psychology & Asymmetric Error-Cost Critic"),
    ("R08", "6-Month Model Spillover Critic (Zhang Tao lens: appreciates vs. obsoleted)"),
    ("R09", "Founder-Market Fit & Small-Team Deliverability Auditor (Hu Yuanming lens)"),
    ("R10", "Evidence & Epistemic Hygiene Auditor (Xiao Jing lens: facts vs. assumptions)"),
]

JUDGES = [
    ("J01", "Product VP (Day-0 Flow & Retention)", "Product"),
    ("J02", "HCI & Workflow Design Director", "Product"),
    ("J03", "SMB / Consumer Monetization VP", "Product"),
    ("J04", "Category & Positioning Strategist", "Product"),
    ("J05", "Tier-1 AI VC Partner (Zhu Xiaohu 3S Lens)", "Venture"),
    ("J06", "Vertical SaaS Early-Stage Investor", "Venture"),
    ("J07", "PLG & Overseas GTM Investor", "Venture"),
    ("J08", "Anti-Hype Value & Unit-Economics Investor", "Venture"),
    ("J09", "Serial Founder ($20M+ ARR)", "Founder"),
    ("J10", "Technical Founder (Hu Yuanming Founder-Fit Lens)", "Founder"),
    ("J11", "Bootstrapped Indie SaaS Founder", "Founder"),
    ("J12", "AI Architecture & 6-Month Spillover Strategist (Zhang Tao Lens)", "Founder"),
]

# === SCHEMAS ===
SCOUT_SCHEMA = {
    "type": "object",
    "properties": {
        "candidate_id": {"type": "string"},
        "pitch_one_liner": {"type": "string"},
        "real_incumbents_and_prices": {"type": "string"},
        "big_tech_free_test_answer": {"type": "string"},
        "six_month_model_spillover": {"type": "string"},
        "viral_or_retention_hook": {"type": "string"},
        "fatal_risk": {"type": "string"},
        "unknown_evidence_needed": {"type": "string"},
        "anchor_price_usd": {"type": "number"},
    },
    "required": [
        "candidate_id",
        "pitch_one_liner",
        "real_incumbents_and_prices",
        "big_tech_free_test_answer",
        "six_month_model_spillover",
        "viral_or_retention_hook",
        "fatal_risk",
        "unknown_evidence_needed",
        "anchor_price_usd",
    ],
}

BUYER_SCHEMA = {
    "type": "object",
    "properties": {
        "persona_id": {"type": "string"},
        "segment": {"type": "string"},
        "pain_severity_1_to_10": {"type": "integer"},
        "top_pick_id": {"type": "string"},
        "reject_as_gimmick_id": {"type": "string"},
        "would_pay_standalone": {"type": "boolean"},
        "monthly_wtp_usd": {"type": "number"},
        "honest_verdict": {"type": "string"},
        "dealbreaker": {"type": "string"},
    },
    "required": [
        "persona_id",
        "segment",
        "pain_severity_1_to_10",
        "top_pick_id",
        "reject_as_gimmick_id",
        "would_pay_standalone",
        "monthly_wtp_usd",
        "honest_verdict",
        "dealbreaker",
    ],
}

REDTEAM_SCHEMA = {
    "type": "object",
    "properties": {
        "analyst_id": {"type": "string"},
        "analyst_role": {"type": "string"},
        "strongest_survivor_id": {"type": "string"},
        "most_dangerous_trap_id": {"type": "string"},
        "sharpest_attack": {"type": "string"},
        "survival_requirement": {"type": "string"},
    },
    "required": [
        "analyst_id",
        "analyst_role",
        "strongest_survivor_id",
        "most_dangerous_trap_id",
        "sharpest_attack",
        "survival_requirement",
    ],
}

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


def load_evidence_ledger() -> str:
    if EVIDENCE_LEDGER_PATH.exists():
        return EVIDENCE_LEDGER_PATH.read_text(encoding="utf-8")[:16000]
    return "No Phase 0 web evidence ledger supplied. Explicitly mark unverified external facts as UNKNOWN."


async def safe_agent(prompt, schema, role, type_name="research", model="flash"):
    for attempt in range(2):
        try:
            return await agent(
                prompt,
                schema=schema,
                role=role,
                type_name=type_name,
                model=model,
            )
        except Exception as exc:
            if attempt == 1:
                return {"_error": str(exc), "_role": role}
    return {"_error": "unknown", "_role": role}


async def run():
    evidence_text = load_evidence_ledger()
    valid_ids = [cid for cid, _ in CANDIDATES]
    valid_set = set(valid_ids)
    valid_ids_str = ", ".join(valid_ids)

    phase("Phase 1: Evidence-Grounded Domain Scouts")
    scouts_raw = await parallel(
        CANDIDATES,
        lambda c: safe_agent(
            f"You are an evidence-disciplined market scout evaluating `{c[0]}` ({c[1]}).\n"
            f"Scope:\n{SCOPE_BOUNDARY}\n\n"
            f"Verified Web Evidence Ledger (do not fabricate missing facts; mark unknowns):\n{evidence_text}\n\n"
            f"Call `finish` with strict JSON only (no other tools). Set candidate_id='{c[0]}'.",
            SCOUT_SCHEMA,
            role=f"Scout {c[0]}",
            model="flash",
        ),
    )
    scouts_ok = [r for r in scouts_raw if "_error" not in r]
    catalog = "\n".join(
        f"- `{s['candidate_id']}` (${s['anchor_price_usd']}/mo): {s['pitch_one_liner']} | "
        f"Incumbents: {s['real_incumbents_and_prices']} | Risk: {s['fatal_risk']}"
        for s in scouts_ok
    )

    phase("Phase 2: Heterogeneous Buyer Simulation (waves of 17)")
    buyers_raw = []
    for i in range(0, len(BUYER_PERSONAS), 17):
        wave = BUYER_PERSONAS[i : i + 17]
        res = await parallel(
            wave,
            lambda b: safe_agent(
                f"Embody persona {b[0]} ({b[2]}): {b[1]}. Be brutally honest and budget-conscious.\n"
                f"Candidates (you may choose `null_hypothesis` if none deserves a standalone product):\n{catalog}\n"
                f"Call `finish` with strict JSON only. Valid IDs: {valid_ids_str}.",
                BUYER_SCHEMA,
                role=f"Buyer {b[0]} ({b[2]})",
                model="flash",
            ),
        )
        buyers_raw.extend(res)
    buyers_ok = [r for r in buyers_raw if "_error" not in r]

    stats = {
        cid: {"candidate_id": cid, "votes": 0, "paying": 0, "rev_usd": 0.0, "gimmick_rejects": 0, "quotes": []}
        for cid in valid_ids
    }
    for r in buyers_ok:
        tp = r.get("top_pick_id", "null_hypothesis")
        if tp not in valid_set:
            tp = "null_hypothesis"
        stats[tp]["votes"] += 1
        wtp = float(r.get("monthly_wtp_usd", 0) or 0)
        if tp != "null_hypothesis" and r.get("would_pay_standalone") and wtp > 0:
            stats[tp]["paying"] += 1
            stats[tp]["rev_usd"] += wtp
        if len(stats[tp]["quotes"]) < 4:
            stats[tp]["quotes"].append(f"{r['persona_id']}(${int(wtp)}): {r.get('honest_verdict', '')}")
        rj = r.get("reject_as_gimmick_id")
        if rj in valid_set:
            stats[rj]["gimmick_rejects"] += 1

    board_summary = "\n".join(
        f"- `{s['candidate_id']}`: votes={s['votes']} paying={s['paying']} rev=${s['rev_usd']:.0f} "
        f"rejects={s['gimmick_rejects']} | quotes={'; '.join(s['quotes'][:2])}"
        for s in stats.values()
    )

    phase("Phase 3: Commercial, Incumbent & Trajectory Red-Team")
    redteam_raw = await parallel(
        REDTEAM_ROLES,
        lambda a: safe_agent(
            f"You are brutal critic {a[0]} — {a[1]}.\nScope:\n{SCOPE_BOUNDARY}\n"
            f"Founder Profile:\n{FOUNDER_PROFILE or 'Pure market mode'}\n\n"
            f"Evidence:\n{evidence_text[:6000]}\n\nBuyer Results:\n{board_summary}\n\n"
            f"Call `finish` with strict JSON only. Valid IDs: {valid_ids_str}.",
            REDTEAM_SCHEMA,
            role=f"RedTeam {a[0]}",
            model="flash",
        ),
    )
    redteam_ok = [r for r in redteam_raw if "_error" not in r]
    rt_summary = "\n".join(
        f"- [{r['analyst_id']}] survivor=`{r['strongest_survivor_id']}` trap=`{r['most_dangerous_trap_id']}` | {r['sharpest_attack']}"
        for r in redteam_ok
    )

    phase("Phase 4: 4-Pillar Expert Constitution Jury")
    judges_raw = await parallel(
        JUDGES,
        lambda j: safe_agent(
            f"You are senior judge {j[0]} — {j[1]} ({j[2]}).\n"
            f"Apply ALL FOUR lenses: Xiao Jing (verified evidence & unknowns), Zhu Xiaohu (3S + Big-Tech Free Test), "
            f"Hu Yuanming (Founder-Fit & verifiable loops), Zhang Tao (6-month model spillover).\n"
            f"Founder Profile:\n{FOUNDER_PROFILE or 'Pure market mode'}\n\n"
            f"Buyer Data:\n{board_summary}\n\nRed-Team:\n{rt_summary}\n\n"
            f"Call `finish` with strict JSON only. Valid IDs: {valid_ids_str}.",
            JUDGE_V2_SCHEMA,
            role=f"Judge {j[0]} ({j[2]})",
            model="flash",
        ),
    )
    judges_ok = [r for r in judges_raw if "_error" not in r]

    j_scores = defaultdict(list)
    j_r1 = Counter()
    for r in judges_ok:
        if r.get("rank_1_id") in valid_set:
            j_r1[r["rank_1_id"]] += 1
        for s in r.get("scores", []):
            cid = s.get("candidate_id")
            val = s.get("score_1_to_10")
            if cid in valid_set and isinstance(val, (int, float)):
                j_scores[cid].append(float(val))

    leaderboard = []
    for cid in valid_ids:
        sc = j_scores[cid]
        leaderboard.append({
            **stats[cid],
            "avg_judge_score": round(sum(sc) / len(sc), 2) if sc else 0.0,
            "judge_rank1_votes": j_r1[cid],
        })
    leaderboard.sort(key=lambda x: (x["avg_judge_score"], x["judge_rank1_votes"], x["rev_usd"]), reverse=True)

    payload = {
        "counts": {
            "scouts_ok": len(scouts_ok),
            "buyers_ok": len(buyers_ok),
            "redteam_ok": len(redteam_ok),
            "judges_ok": len(judges_ok),
        },
        "leaderboard": leaderboard,
        "scouts": scouts_ok,
        "buyers": buyers_ok,
        "redteam": redteam_ok,
        "judges": judges_ok,
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(payload["counts"], ensure_ascii=False))
    for row in leaderboard:
        print(f"{row['candidate_id']:24s} | votes={row['votes']:2d} rev=${row['rev_usd']:4.0f} judge={row['avg_judge_score']:4.2f} (r1={row['judge_rank1_votes']})")


await run()
