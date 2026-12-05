---
name: autoresearch-decision-flow
description: >-
  Maintain a single-source-of-truth decision graph, conditional-rejection registry,
  external prior provenance log, regression anchor tracker, and interactive HTML
  dashboard for multi-iteration Auto-Research campaigns while minimizing token usage.
  Use whenever running multi-turn R&D, architecture exploration, model training/eval
  loops, or whenever the user asks to track research decisions, pivots, lessons
  learned, or build a live decision flow.
---

# Auto-Research Decision Flow & Memory

Keep research memory accurate across long sessions and context compaction **without** burning tokens on raw HTML or full-log re-reads.

## Core Architecture (Single Source of Truth)

Maintain **one** compact JSON file (`decision_graph.json`) in the active campaign directory and drive all views through [scripts/decision_flow.py](./scripts/decision_flow.py):

- `decision_graph.json` — authoritative state (concise phrases only; never paste raw logs or long paper abstracts).
- `decision_flow.html` — auto-rendered interactive dashboard (user-facing artifact; **never hand-edit HTML**).
- `AUTORESEARCH_LEDGER.md` — auto-rendered compact Markdown ledger for grep/diff.

## Six Required Memory Blocks

1. **`north_star_directives`**: User-defined problem boundaries and explicit corrections (prevents goal drift across compactions).
2. **`eval_contract` & `regression_anchors`**: Credible automated gates + visual inspection protocol + fixed Good-Case anchors + `eval_blindspots` log (whenever visual inspection catches a metric lie, upgrade the contract here).
3. **`layers` (Decision Tree / DAG + `phase_gates` + `review_gates`)**:
   - Every node supports `parents: ["N0", ...]` and `edge_label` (concise branch reason on the connecting arrow) so forks, merges, and pruned branches render as a real interactive SVG tree/DAG.
   - Statuses: `done`, `promoted`, `live`, `next` (current phase), `queued` (deferred to next phase with explicit `unlock_gate` — ceiling first, compress/optimize later), `rejected`.
   - Record `hypothesis`, `rationale`, `metrics`, `anchor_deltas` (vs previous champion), `review_gate` (e.g., Codex `gpt-6.2-astra` job ID + P0/P1 fixes), `prior_refs`, and `outputs`.
4. **`conditional_rejections`** *(NEVER use a blind `do_not_retry` blacklist)*:
   - Every failed or deferred idea MUST record all four fields or validation fails:
     - `what_failed` (observed failure + metric/artifact evidence)
     - `exact_setting` (full base model, data mix, hyperparams, exporter/runtime, eval setup)
     - `root_cause` (mechanistic cause)
     - `reopen_if` (explicit precondition change that makes the idea worth revisiting)
5. **`external_priors`**: Lessons distilled from papers, surveys, open-source codebases, peer agents/sessions, and user insights.
   - Required fields: `id`, `source_type` (`paper|survey|codebase|peer_sync|user_insight`), `citation` (exact arXiv+equation, survey section, repo+file:line, conversation ID, or Notion URL), `takeaway`, `applicability`, `status` (`adopted|adapted|queued|deferred`), `linked_nodes`.
6. **`live_cluster`**: Active compute/work tracks (`host`, `job`, `status`, `step`, `total`, `metric`, `eta`).

## Token-Saving Operating Discipline

- **Recover memory in ~250 tokens**: After compaction or at session start, run `summary` instead of reading the full JSON/HTML/Markdown:
  ```bash
  python3 ~/.gemini/config/skills/autoresearch-decision-flow/scripts/decision_flow.py summary decision_graph.json
  ```
- **Update incrementally, never rewrite HTML**: Use `patch` with `--render-html` and `--render-md`:
  ```bash
  python3 ~/.gemini/config/skills/autoresearch-decision-flow/scripts/decision_flow.py patch decision_graph.json \
    --op add_prior \
    --data '{"id":"P1","source_type":"paper","citation":"M2R (arXiv:2611.32445 Eq. A5)","takeaway":"Box-aligned 3D RoPE + block-diagonal ref readout prevents distractor bleed.","applicability":"3D proxy with per-instance masks","status":"adopted","linked_nodes":["N3"]}' \
    --render-html decision_flow.html --render-md AUTORESEARCH_LEDGER.md
  ```
- **Strict update cadence**:
  - **DO update**: milestone eval landed, architecture fork/pivot, conditional rejection added, user directive/correction received, major external prior ingested, or adversarial review completed.
  - **DO NOT update**: routine hourly heartbeats or minor step-count ticks (reply with a 1-line heartbeat instead).
- **Keep entries terse**: 1–2 crisp sentences per field; point to file paths/URLs for details.

## Quick Commands

| Action | Command |
| :--- | :--- |
| Initialize empty graph | `python3 .../decision_flow.py init decision_graph.json --title "<Campaign Title>"` |
| Low-token memory recall | `python3 .../decision_flow.py summary decision_graph.json` |
| Validate schema & links | `python3 .../decision_flow.py validate decision_graph.json` |
| Render HTML + Markdown | `python3 .../decision_flow.py render decision_graph.json --html decision_flow.html --md AUTORESEARCH_LEDGER.md` |
| Incremental patch + render | `python3 .../decision_flow.py patch decision_graph.json --op <op> --data '<json>' --render-html ... --render-md ...` |

Supported `--op` values: `add_directive`, `upsert_cluster`, `add_layer`, `upsert_node`, `add_rejection`, `add_prior`, `add_anchor`, `add_blindspot`, `set_eval_contract`.

## Anti-Overfit & Review Checklist (Before Promoting a Node)

1. Verified against **all** `regression_anchors` with `anchor_deltas` vs previous champion (no silent regression).
2. Visual / qualitative artifacts directly inspected (side-by-side or zoomed crops, not aggregate loss alone).
3. Non-trivial architecture/code changes passed external adversarial review (e.g., read-only Codex `gpt-6.2-astra`) with P0/P1 findings resolved; no single-case heuristic patches.
4. Any newly uncovered metric failure added to `eval_contract.blindspots`.

Reference example: [examples/sample_graph.json](./examples/sample_graph.json).
