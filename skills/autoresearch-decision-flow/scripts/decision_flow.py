#!/usr/bin/env python3
"""Single-source-of-truth CLI for Auto-Research Decision Tree & Dataflow Memory.

Pure Python 3 stdlib (zero external dependencies).
Supports: init, validate (with DAG cycle check), summary (low-token ASCII tree recall),
patch (incremental update), render (interactive SVG Decision Tree/Dataflow HTML + Markdown).
"""
from __future__ import annotations

import argparse
from datetime import datetime
import html
import json
from pathlib import Path
import sys
from typing import Any

VALID_NODE_STATUSES = {"done", "promoted", "live", "next", "queued", "rejected"}
VALID_PRIOR_TYPES = {"paper", "survey", "codebase", "peer_sync", "user_insight"}
VALID_PRIOR_STATUSES = {"adopted", "adapted", "queued", "deferred"}


def now_iso() -> str:
    return datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z").strip()


def empty_graph(title: str, subtitle: str = "") -> dict[str, Any]:
    return {
        "schema_version": "1.1",
        "title": title,
        "subtitle": subtitle or "Interactive Auto-Research decision tree, dataflow provenance, and conditional rejections.",
        "updated_at": now_iso(),
        "default_selected": "",
        "north_star_directives": [],
        "eval_contract": {
            "summary": "",
            "hard_gates": [],
            "visual_protocol": "",
            "blindspots": [],
        },
        "regression_anchors": [],
        "live_cluster": [],
        "layers": [],
        "conditional_rejections": [],
        "external_priors": [],
    }


def _non_empty_str(val: Any) -> bool:
    return isinstance(val, str) and bool(val.strip())


def _all_nodes(graph: dict[str, Any]) -> list[dict[str, Any]]:
    return [n for layer in graph.get("layers", []) for n in layer.get("nodes", [])]


def _resolve_edges(graph: dict[str, Any]) -> list[tuple[str, str, str]]:
    """Return directed (parent_id, child_id, label) edges.

    Uses explicit node['parents'] when provided; otherwise falls back to connecting
    from the previous layer's non-rejected node(s) so legacy layer-only graphs work too.
    """
    edges: list[tuple[str, str, str]] = []
    layers = graph.get("layers", [])
    prev_ids: list[str] = []
    for layer in layers:
        cur_ids: list[str] = []
        for node in layer.get("nodes", []):
            nid = node.get("id", "")
            cur_ids.append(nid)
            parents = node.get("parents")
            if parents is not None:
                labels_map = node.get("edge_labels") or {}
                for pid in parents:
                    lbl = labels_map.get(pid, node.get("edge_label", ""))
                    edges.append((pid, nid, lbl))
            elif prev_ids:
                for pid in prev_ids:
                    edges.append((pid, nid, node.get("edge_label", "")))
        alive = [n.get("id", "") for n in layer.get("nodes", []) if n.get("status") != "rejected"]
        prev_ids = alive if alive else cur_ids
    return edges


def validate_graph(graph: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if not _non_empty_str(graph.get("title")):
        errors.append("Missing non-empty top-level 'title'.")

    node_ids: set[str] = set()
    for li, layer in enumerate(graph.get("layers", [])):
        if not _non_empty_str(layer.get("title")):
            errors.append(f"layers[{li}]: missing 'title'.")
        for ni, node in enumerate(layer.get("nodes", [])):
            nid = node.get("id", "")
            if not _non_empty_str(nid):
                errors.append(f"layers[{li}].nodes[{ni}]: missing 'id'.")
            elif nid in node_ids:
                errors.append(f"Duplicate node id: {nid!r}.")
            else:
                node_ids.add(nid)
            status = node.get("status", "")
            if status not in VALID_NODE_STATUSES:
                errors.append(f"Node {nid!r}: invalid status {status!r} (valid: {sorted(VALID_NODE_STATUSES)}).")
            if not _non_empty_str(node.get("title")):
                errors.append(f"Node {nid!r}: missing 'title'.")
            if status == "queued" and not _non_empty_str(node.get("unlock_gate")):
                errors.append(f"Queued node {nid!r} must specify 'unlock_gate'.")
            if status == "promoted" and not node.get("metrics"):
                errors.append(f"Promoted node {nid!r} must include quantitative 'metrics'.")

    # Validate explicit parent references and ensure DAG is acyclic.
    adj: dict[str, list[str]] = {nid: [] for nid in node_ids}
    for node in _all_nodes(graph):
        nid = node.get("id", "")
        for pid in node.get("parents") or []:
            if pid not in node_ids:
                errors.append(f"Node {nid!r}: parent {pid!r} not found in layers.")
            elif pid == nid:
                errors.append(f"Node {nid!r}: self-cycle in parents.")
            else:
                adj[pid].append(nid)

    color: dict[str, int] = {}
    def dfs(u: str) -> bool:
        color[u] = 1
        for v in adj.get(u, []):
            c = color.get(v, 0)
            if c == 1:
                return True
            if c == 0 and dfs(v):
                return True
        color[u] = 2
        return False

    for nid in sorted(node_ids):
        if color.get(nid, 0) == 0 and dfs(nid):
            errors.append(f"Cycle detected in decision DAG involving node {nid!r}.")
            break

    rejection_ids: set[str] = set()
    for ri, rej in enumerate(graph.get("conditional_rejections", [])):
        rid = rej.get("id", f"idx:{ri}")
        if not _non_empty_str(rej.get("id")):
            errors.append(f"conditional_rejections[{ri}]: missing 'id'.")
        elif rid in rejection_ids:
            errors.append(f"Duplicate conditional_rejection id: {rid!r}.")
        else:
            rejection_ids.add(rid)
        for req in ("title", "what_failed", "exact_setting", "root_cause", "reopen_if"):
            if not _non_empty_str(rej.get(req)):
                errors.append(f"conditional_rejections[{rid}]: missing required field {req!r} (never record unconditioned blacklists).")
        for nid in rej.get("linked_nodes", []):
            if nid not in node_ids:
                errors.append(f"conditional_rejections[{rid}]: linked_node {nid!r} not found in layers.")

    prior_ids: set[str] = set()
    for pi, pr in enumerate(graph.get("external_priors", [])):
        pid = pr.get("id", f"idx:{pi}")
        if not _non_empty_str(pr.get("id")):
            errors.append(f"external_priors[{pi}]: missing 'id'.")
        elif pid in prior_ids:
            errors.append(f"Duplicate external_prior id: {pid!r}.")
        else:
            prior_ids.add(pid)
        if pr.get("source_type") not in VALID_PRIOR_TYPES:
            errors.append(f"external_priors[{pid}]: invalid source_type {pr.get('source_type')!r}.")
        if pr.get("status") not in VALID_PRIOR_STATUSES:
            errors.append(f"external_priors[{pid}]: invalid status {pr.get('status')!r}.")
        for req in ("citation", "takeaway", "applicability"):
            if not _non_empty_str(pr.get(req)):
                errors.append(f"external_priors[{pid}]: missing required field {req!r}.")
        for nid in pr.get("linked_nodes", []):
            if nid not in node_ids:
                errors.append(f"external_priors[{pid}]: linked_node {nid!r} not found in layers.")

    for node in _all_nodes(graph):
        for pid in node.get("prior_refs", []):
            if pid not in prior_ids:
                errors.append(f"Node {node.get('id')!r}: prior_ref {pid!r} not found in external_priors.")
        for rid in node.get("rejection_refs", []):
            if rid not in rejection_ids:
                errors.append(f"Node {node.get('id')!r}: rejection_ref {rid!r} not found in conditional_rejections.")

    return errors


def _ascii_tree_lines(graph: dict[str, Any]) -> list[str]:
    nodes_by_id = {n["id"]: n for n in _all_nodes(graph)}
    edges = _resolve_edges(graph)
    children: dict[str, list[tuple[str, str]]] = {nid: [] for nid in nodes_by_id}
    has_parent: set[str] = set()
    for p, c, lbl in edges:
        if p in nodes_by_id and c in nodes_by_id:
            children[p].append((c, lbl))
            has_parent.add(c)
    roots = [nid for nid in nodes_by_id if nid not in has_parent]
    out: list[str] = []
    seen: set[str] = set()

    def walk(nid: str, prefix: str, edge_lbl: str, is_last: bool, is_root: bool) -> None:
        n = nodes_by_id[nid]
        branch = "" if is_root else ("└─ " if is_last else "├─ ")
        el = f"({edge_lbl}) " if edge_lbl else ""
        tag = f"[{nid}|{n.get('status')}]"
        ms = " · ".join(n.get("metrics", [])[:2])
        suffix = f" :: {ms}" if ms else ""
        if nid in seen:
            out.append(f"{prefix}{branch}{el}{tag} (merge ref)")
            return
        seen.add(nid)
        out.append(f"{prefix}{branch}{el}{tag} {n.get('title','')}{suffix}")
        kids = children.get(nid, [])
        next_prefix = prefix + ("" if is_root else ("   " if is_last else "│  "))
        for idx, (cid, clbl) in enumerate(kids):
            walk(cid, next_prefix, clbl, idx == len(kids) - 1, False)

    for i, r in enumerate(roots):
        walk(r, "", "", i == len(roots) - 1, True)
    return out


def build_summary(graph: dict[str, Any]) -> str:
    """Ultra-compact (~250-450 token) memory recall digest with ASCII decision tree."""
    lines: list[str] = [
        f"# {graph.get('title', 'Auto-Research')} (updated {graph.get('updated_at', '-')})",
    ]
    dirs = graph.get("north_star_directives", [])
    if dirs:
        lines.append("## North-Star Directives")
        for d in dirs:
            lines.append(f"- [{d.get('id','-')}] {d.get('rule','')} (src: {d.get('source','user')})")

    ec = graph.get("eval_contract", {})
    if ec.get("summary") or ec.get("hard_gates"):
        gates = ", ".join(ec.get("hard_gates", []))
        lines.append(f"## Eval Contract: {ec.get('summary','')}" + (f" | Gates: {gates}" if gates else ""))
    if ec.get("blindspots"):
        latest_bs = ec["blindspots"][-2:]
        lines.append("  Recent blindspots: " + "; ".join(f"{b.get('id','?')}: {b.get('issue','')}" for b in latest_bs))

    anchors = graph.get("regression_anchors", [])
    if anchors:
        lines.append("## Regression Anchors: " + ", ".join(f"{a.get('id')}[{a.get('name','')}]={a.get('best','-')}" for a in anchors))

    cluster = graph.get("live_cluster", [])
    if cluster:
        lines.append("## Live Tracks")
        for c in cluster:
            lines.append(f"- {c.get('host')} [{c.get('status')}]: {c.get('job')} ({c.get('step',0)}/{c.get('total',0)}, {c.get('eta','-')})")

    tree_lines = _ascii_tree_lines(graph)
    if tree_lines:
        lines.append("## Decision Tree")
        lines.extend(tree_lines)

    rejs = graph.get("conditional_rejections", [])
    if rejs:
        lines.append("## Conditional Rejections (Reopen Conditions)")
        for r in rejs:
            lines.append(f"- [{r.get('id')}] {r.get('title')} -> REOPEN IF: {r.get('reopen_if')}")

    priors = graph.get("external_priors", [])
    if priors:
        lines.append("## External Priors")
        for p in priors:
            lines.append(f"- [{p.get('id')}|{p.get('source_type')}|{p.get('status')}] {p.get('citation')} :: {p.get('takeaway')}")

    return "\n".join(lines) + "\n"


def render_markdown(graph: dict[str, Any]) -> str:
    lines: list[str] = [
        f"# {graph.get('title', 'Auto-Research Ledger')}",
        "",
        f"> Last updated: `{graph.get('updated_at', '-')}` | {graph.get('subtitle', '')}",
        "",
    ]
    dirs = graph.get("north_star_directives", [])
    if dirs:
        lines += ["## 1. North-Star Directives & User Corrections", ""]
        for d in dirs:
            lines.append(f"- **`{d.get('id', '-')}`** ({d.get('date', '-')}, {d.get('source', 'user')}): {d.get('rule', '')}")
        lines.append("")

    ec = graph.get("eval_contract", {})
    anchors = graph.get("regression_anchors", [])
    if ec.get("summary") or anchors:
        lines += ["## 2. Eval Contract & Regression Anchors", ""]
        if ec.get("summary"):
            lines.append(f"- **Contract**: {ec['summary']}")
        if ec.get("hard_gates"):
            lines.append(f"- **Hard Gates**: {' | '.join(ec['hard_gates'])}")
        if ec.get("visual_protocol"):
            lines.append(f"- **Visual Protocol**: {ec['visual_protocol']}")
        if anchors:
            lines += ["", "| Anchor ID | Case / Target | Champion Benchmark | Notes |", "| :--- | :--- | :--- | :--- |"]
            for a in anchors:
                lines.append(f"| `{a.get('id','')}` | {a.get('name','')} | {a.get('best','')} | {a.get('note','')} |")
        if ec.get("blindspots"):
            lines += ["", "### Eval Blindspots Caught & Upgraded", ""]
            for b in ec["blindspots"]:
                lines.append(f"- **`{b.get('id','-')}`**: {b.get('issue','')} -> **Fix**: {b.get('upgrade','')}")
        lines.append("")

    tree_lines = _ascii_tree_lines(graph)
    if tree_lines:
        lines += ["## 3. Decision Tree & Dataflow Topology", "", "```text", *tree_lines, "```", ""]

    lines += ["| Node / Parents | Status | Title | Key Metrics & Anchor Deltas | Root Cause / Rationale | Review & Outputs |",
              "| :--- | :--- | :--- | :--- | :--- | :--- |"]
    for n in _all_nodes(graph):
        par = ", ".join(n.get("parents") or []) or "root"
        metrics_s = "<br>".join(n.get("metrics", []))
        if n.get("anchor_deltas"):
            metrics_s += "<br>**Δ**: " + "; ".join(f"{k}:{v}" for k, v in n["anchor_deltas"].items())
        rat = n.get("rationale", "")
        if n.get("unlock_gate"):
            rat = f"**Unlock if**: {n['unlock_gate']}. " + rat
        rev = n.get("review_gate", "")
        outs = ", ".join(f"`{o}`" for o in n.get("outputs", []))
        rev_out = (f"Review: {rev}<br>" if rev else "") + outs
        lines.append(
            f"| `{n.get('id')}` ← `{par}` | `{n.get('status')}` | **{n.get('title','')}** | "
            f"{metrics_s or '-'} | {rat or '-'} | {rev_out or '-'} |"
        )
    lines.append("")

    rejs = graph.get("conditional_rejections", [])
    if rejs:
        lines += ["## 4. Conditional Rejections (Setting-Scoped — Never Blind Blacklists)", ""]
        for r in rejs:
            lines += [
                f"### `{r['id']}` · {r['title']}",
                f"- **What Failed**: {r['what_failed']}",
                f"- **Exact Setting & Preconditions**: {r['exact_setting']}",
                f"- **Root Cause**: {r['root_cause']}",
                f"- **Reopen If**: {r['reopen_if']}",
                "",
            ]

    priors = graph.get("external_priors", [])
    if priors:
        lines += ["## 5. External Priors, Papers & Cross-Team Provenance", ""]
        lines += ["| ID | Type | Status | Exact Citation / Source | Distilled Mechanism | Applicability | Linked Nodes |",
                  "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |"]
        for p in priors:
            ln = ", ".join(f"`{x}`" for x in p.get("linked_nodes", [])) or "-"
            lines.append(
                f"| `{p['id']}` | `{p['source_type']}` | `{p['status']}` | {p['citation']} | "
                f"{p['takeaway']} | {p['applicability']} | {ln} |"
            )
        lines.append("")

    return "\n".join(lines)


def render_html(graph: dict[str, Any]) -> str:
    payload = dict(graph)
    payload["_resolved_edges"] = [
        {"from": p, "to": c, "label": lbl} for p, c, lbl in _resolve_edges(graph)
    ]
    safe_json = json.dumps(payload, ensure_ascii=False).replace("</script>", "<\\/script>")
    title_esc = html.escape(graph.get("title", "Auto-Research Decision Tree"))
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title_esc}</title>
  <style>
    :root {{
      --bg: var(--background, #0d1017);
      --panel: var(--card, #151923);
      --panel-2: var(--secondary, #1d2331);
      --fg: var(--foreground, #eaf0fa);
      --muted: var(--muted-foreground, #8e9ab2);
      --line: var(--border, #293246);
      --accent: var(--primary, #3b82f6);
      --ok: var(--success, #10b981);
      --warn: var(--warning, #f59e0b);
      --bad: var(--error, #ef4444);
      --prior: #a855f7;
      --mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "PingFang SC", "Noto Sans SC", sans-serif;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: var(--bg); color: var(--fg); font-family: var(--sans); line-height: 1.45; }}
    .wrap {{ max-width: 1380px; margin: 0 auto; padding: 12px; display: flex; flex-direction: column; gap: 10px; }}
    .card {{ background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: 12px 14px; }}
    .row {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; }}
    .title {{ font-size: 16px; font-weight: 700; margin: 2px 0; }}
    .sub {{ font-size: 12px; color: var(--muted); margin: 0; }}
    .pill {{ display: inline-flex; align-items: center; gap: 5px; font-size: 11px; font-family: var(--mono); padding: 2px 8px; border-radius: 999px; border: 1px solid var(--line); }}
    .pill.live {{ border-color: var(--ok); color: var(--ok); }}
    .pill.promoted {{ border-color: var(--accent); color: var(--accent); }}
    .pill.done {{ border-color: var(--accent); color: var(--fg); }}
    .pill.next {{ border-color: var(--warn); color: var(--warn); }}
    .pill.queued {{ border-color: var(--muted); color: var(--muted); }}
    .pill.rejected {{ border-color: var(--bad); color: var(--bad); }}
    .pill.prior {{ border-color: var(--prior); color: var(--prior); }}
    .dot {{ width: 7px; height: 7px; border-radius: 50%; background: currentColor; display: inline-block; }}
    .tabs {{ display: flex; flex-wrap: wrap; gap: 5px; align-items: center; }}
    .btn {{ background: var(--panel-2); color: var(--fg); border: 1px solid var(--line); border-radius: 8px; padding: 5px 10px; font-size: 12px; cursor: pointer; }}
    .btn:hover {{ border-color: var(--accent); }}
    .btn.active {{ background: var(--accent); border-color: var(--accent); color: #fff; font-weight: 600; }}
    .north {{ margin-top: 8px; padding: 7px 10px; border-radius: 8px; background: var(--bg); border-left: 3px solid var(--warn); font-size: 12px; }}
    .strip {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 8px; margin-top: 8px; }}
    .track {{ background: var(--bg); border: 1px solid var(--line); border-radius: 9px; padding: 8px 10px; font-size: 11.5px; }}
    .bar {{ height: 5px; background: var(--panel-2); border-radius: 999px; overflow: hidden; margin: 5px 0; }}
    .bar > div {{ height: 100%; background: var(--ok); }}
    .split {{ display: grid; grid-template-columns: minmax(0, 1.95fr) minmax(300px, 1fr); gap: 10px; align-items: start; }}
    @media (max-width: 960px) {{ .split {{ grid-template-columns: 1fr; }} }}
    .canvas-wrap {{
      position: relative; overflow: auto; min-height: 460px; max-height: 74vh;
      background: radial-gradient(circle at 1px 1px, rgba(142,154,178,.14) 1px, transparent 0);
      background-size: 22px 22px; background-color: var(--bg);
      border: 1px solid var(--line); border-radius: 10px; padding: 8px;
    }}
    svg.dag {{ display: block; user-select: none; }}
    .edge {{ fill: none; stroke-width: 2.2; transition: opacity .18s, stroke-width .18s; }}
    .edge.live {{ stroke: var(--ok); stroke-dasharray: 7 5; animation: flowDash 1s linear infinite; stroke-width: 2.6; }}
    .edge.promoted, .edge.done {{ stroke: var(--accent); stroke-width: 2.4; }}
    .edge.rejected {{ stroke: var(--bad); stroke-dasharray: 5 4; opacity: .82; }}
    .edge.queued, .edge.next {{ stroke: var(--warn); stroke-dasharray: 5 4; }}
    .edge.prior-edge {{ stroke: var(--prior); stroke-dasharray: 3 4; stroke-width: 1.6; opacity: .7; }}
    .edge.dim {{ opacity: .16 !important; }}
    .edge.hi {{ opacity: 1 !important; stroke-width: 3.1 !important; }}
    @keyframes flowDash {{ to {{ stroke-dashoffset: -24; }} }}
    .node-g {{ cursor: pointer; transition: opacity .18s; }}
    .node-g.dim {{ opacity: .24; }}
    .node-rect {{ fill: var(--panel); stroke: var(--line); stroke-width: 1.5; rx: 10; ry: 10; }}
    .node-g:hover .node-rect {{ stroke: var(--accent); stroke-width: 2; }}
    .node-g.sel .node-rect {{ stroke: var(--accent); stroke-width: 2.6; filter: drop-shadow(0 0 8px rgba(59,130,246,.35)); }}
    .node-g.live .node-rect {{ stroke: var(--ok); stroke-width: 2; }}
    .node-g.rejected .node-rect {{ stroke: var(--bad); stroke-dasharray: 4 3; }}
    .node-g.queued .node-rect {{ stroke: var(--warn); stroke-dasharray: 4 3; }}
    .prior-rect {{ fill: #1d152a; stroke: var(--prior); stroke-width: 1.4; stroke-dasharray: 3 2; rx: 8; ry: 8; }}
    .sticky {{ position: sticky; top: 10px; }}
    .kv {{ font-size: 12px; margin-top: 8px; }}
    .kv b {{ display: block; font-size: 11px; color: var(--muted); margin-bottom: 3px; }}
    .box {{ background: var(--bg); border: 1px solid var(--line); border-radius: 8px; padding: 8px 10px; font-size: 12px; }}
    .chips {{ display: flex; flex-wrap: wrap; gap: 5px; margin-top: 5px; }}
    .chip {{ font-size: 11px; font-family: var(--mono); background: var(--panel); border: 1px solid var(--line); padding: 2px 6px; border-radius: 6px; }}
    .link-btn {{ font-family: var(--mono); font-size: 11px; color: var(--accent); background: transparent; border: 1px solid var(--accent); border-radius: 6px; padding: 2px 6px; cursor: pointer; margin: 2px 4px 2px 0; }}
    .link-btn.prior {{ color: var(--prior); border-color: var(--prior); }}
    .link-btn.rej {{ color: var(--bad); border-color: var(--bad); }}
    .reopen {{ border-left: 3px solid var(--ok); padding-left: 8px; }}
    .grid2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 10px; margin-top: 10px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 12px; margin-top: 8px; }}
    th, td {{ text-align: left; padding: 6px 8px; border-bottom: 1px solid var(--line); vertical-align: top; }}
    th {{ color: var(--muted); font-size: 11px; }}
    .hidden {{ display: none; }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="card">
      <div class="row">
        <div>
          <div class="row" style="justify-content:flex-start;gap:8px;">
            <span class="pill live"><span class="dot"></span>DECISION TREE &amp; DATAFLOW</span>
            <span id="updatedAt" class="sub" style="font-family:var(--mono)"></span>
          </div>
          <h1 id="projTitle" class="title"></h1>
          <p id="projSub" class="sub"></p>
        </div>
        <div class="tabs">
          <button class="btn active" id="tab-flow" onclick="setTab('flow')">决策树 / 数据流</button>
          <button class="btn" id="tab-rej" onclick="setTab('rej')">条件化否决 (<span id="cnt-rej">0</span>)</button>
          <button class="btn" id="tab-priors" onclick="setTab('priors')">外部借鉴 (<span id="cnt-priors">0</span>)</button>
          <button class="btn" id="tab-eval" onclick="setTab('eval')">评测与锚点</button>
        </div>
      </div>
      <div id="northBox" class="north hidden"></div>
      <div id="clusterStrip" class="strip"></div>
    </div>

    <div id="view-flow" class="split">
      <div class="card">
        <div class="row" style="margin-bottom:8px;">
          <div class="tabs">
            <button class="btn active" id="dir-TD" onclick="setDir('TD')">决策树 ↓ (自上而下)</button>
            <button class="btn" id="dir-LR" onclick="setDir('LR')">数据流 → (自左向右)</button>
            <button class="btn active" id="btn-priors" onclick="togglePriors()">显示外部借鉴连线</button>
          </div>
          <div class="tabs">
            <button class="btn active" id="flt-all" onclick="setFilter('all')">全树</button>
            <button class="btn" id="flt-spine" onclick="setFilter('spine')">主干+当前</button>
            <button class="btn" onclick="zoomBy(-0.12)">−</button>
            <button class="btn" onclick="resetZoom()">100%</button>
            <button class="btn" onclick="zoomBy(0.12)">+</button>
          </div>
        </div>
        <div class="canvas-wrap" id="canvasWrap">
          <svg id="dagSvg" class="dag" xmlns="http://www.w3.org/2000/svg"></svg>
        </div>
        <div class="row sub" style="margin-top:7px;font-size:11px;">
          <span>提示：点击任意节点高亮其完整上游因果路径 + 外部借鉴注入；悬停可预览分支。</span>
          <span style="font-family:var(--mono)">蓝实线=主干/冠军 · 绿流线=进行中 · 红虚线=条件化剪枝 · 紫虚线=外部经验注入</span>
        </div>
      </div>
      <div class="card sticky" id="inspector"></div>
    </div>

    <div id="view-rej" class="card hidden"></div>
    <div id="view-priors" class="card hidden"></div>
    <div id="view-eval" class="card hidden"></div>
  </div>

  <script>
    const DATA = {safe_json};
    let currentTab = 'flow';
    let layoutDir = 'TD';
    let showPriors = true;
    let treeFilter = 'all';
    let priorTypeFilter = 'all';
    let zoom = 1.0;

    const allNodes = () => (DATA.layers || []).flatMap(l => l.nodes || []);
    const nodeMap = () => Object.fromEntries(allNodes().map(n => [n.id, n]));
    const edgesAll = () => DATA._resolved_edges || [];
    let selectedId = DATA.default_selected || (allNodes().find(n => n.status === 'live') || allNodes()[0] || {{}}).id || '';
    let hoveredId = '';

    const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));
    const visWidth = s => [...String(s ?? '')].reduce((w, ch) => w + (ch.charCodeAt(0) > 255 ? 2 : 1), 0);
    const trunc = (s, maxCols) => {{
      let out = '', w = 0;
      for (const ch of String(s ?? '')) {{
        const cw = ch.charCodeAt(0) > 255 ? 2 : 1;
        if (w + cw > maxCols) return out + '…';
        out += ch; w += cw;
      }}
      return out;
    }};

    function statusColor(st) {{
      return ({{ live:'#10b981', promoted:'#3b82f6', done:'#60a5fa', next:'#f59e0b', queued:'#f59e0b', rejected:'#ef4444' }})[st] || '#8e9ab2';
    }}

    function ancestorAndDescendantSet(focusId) {{
      if (!focusId) return null;
      const keep = new Set([focusId]);
      const es = edgesAll();
      // Walk upstream ancestors
      let changed = true;
      while (changed) {{
        changed = false;
        es.forEach(e => {{ if (keep.has(e.to) && !keep.has(e.from)) {{ keep.add(e.from); changed = true; }} }});
      }}
      // Include immediate children for context
      es.forEach(e => {{ if (e.from === focusId) keep.add(e.to); }});
      // Include linked external priors
      (DATA.external_priors || []).forEach(p => {{
        if ((p.linked_nodes || []).some(id => keep.has(id))) keep.add('PRIOR:' + p.id);
      }});
      return keep;
    }}

    function computeLayout() {{
      const nodes = allNodes();
      const byId = nodeMap();
      let es = edgesAll().filter(e => byId[e.from] && byId[e.to]);

      // Optional spine filter (exclude rejected unless selected)
      let visNodes = nodes;
      if (treeFilter === 'spine') {{
        visNodes = nodes.filter(n => n.status !== 'rejected' || n.id === selectedId);
        const vset = new Set(visNodes.map(n => n.id));
        es = es.filter(e => vset.has(e.from) && vset.has(e.to));
      }}

      // Topological depth
      const depth = {{}};
      visNodes.forEach(n => depth[n.id] = 0);
      for (let iter = 0; iter < visNodes.length; iter++) {{
        es.forEach(e => {{
          if (depth[e.to] < depth[e.from] + 1) depth[e.to] = depth[e.from] + 1;
        }});
      }}

      const ranks = {{}};
      visNodes.forEach(n => {{
        const d = depth[n.id];
        (ranks[d] = ranks[d] || []).push(n);
      }});
      const sortedDepths = Object.keys(ranks).map(Number).sort((a,b) => a - b);

      // Barycenter ordering to reduce crossings
      const posIdx = {{}};
      sortedDepths.forEach(d => {{
        const list = ranks[d];
        if (d > 0) {{
          list.sort((a, b) => {{
            const avg = n => {{
              const ps = es.filter(e => e.to === n.id).map(e => posIdx[e.from]).filter(x => x !== undefined);
              return ps.length ? ps.reduce((s,v)=>s+v,0)/ps.length : 0;
            }};
            return avg(a) - avg(b);
          }});
        }}
        list.forEach((n, i) => posIdx[n.id] = i);
      }});

      const W = 216, H = 82;
      const gapX = layoutDir === 'TD' ? 46 : 96;
      const gapY = layoutDir === 'TD' ? 84 : 38;
      const priorBand = showPriors && (DATA.external_priors || []).length ? (layoutDir === 'TD' ? 210 : 118) : 24;
      const padX = layoutDir === 'TD' ? priorBand : 28;
      const padY = layoutDir === 'TD' ? 28 : priorBand;

      const coords = {{}};
      const maxPerRank = Math.max(1, ...sortedDepths.map(d => ranks[d].length));
      const spanCross = maxPerRank * (layoutDir === 'TD' ? W : H) + (maxPerRank - 1) * (layoutDir === 'TD' ? gapX : gapY);

      sortedDepths.forEach((d, rIdx) => {{
        const list = ranks[d];
        const thisSpan = list.length * (layoutDir === 'TD' ? W : H) + (list.length - 1) * (layoutDir === 'TD' ? gapX : gapY);
        const offset = (spanCross - thisSpan) / 2;
        list.forEach((n, i) => {{
          if (layoutDir === 'TD') {{
            coords[n.id] = {{ x: padX + offset + i * (W + gapX), y: padY + rIdx * (H + gapY), w: W, h: H }};
          }} else {{
            coords[n.id] = {{ x: padX + rIdx * (W + gapX), y: padY + offset + i * (H + gapY), w: W, h: H }};
          }}
        }});
      }});

      // External Prior nodes placed neatly on left rail (TD) or top rail (LR), aligned to linked targets
      const pCoords = {{}};
      const priors = showPriors ? (DATA.external_priors || []) : [];
      const PW = 166, PH = 52;
      priors.forEach((p, idx) => {{
        const linked = (p.linked_nodes || []).map(id => coords[id]).filter(Boolean);
        if (layoutDir === 'TD') {{
          let ty = linked.length ? linked.reduce((s,c)=>s+c.y+c.h/2,0)/linked.length - PH/2 : padY + idx * (PH + 16);
          // Prevent overlap with previous prior box
          Object.values(pCoords).forEach(prev => {{ if (Math.abs(ty - prev.y) < PH + 12) ty = prev.y + PH + 14; }});
          pCoords[p.id] = {{ x: 18, y: Math.max(18, ty), w: PW, h: PH }};
        }} else {{
          let tx = linked.length ? linked.reduce((s,c)=>s+c.x+c.w/2,0)/linked.length - PW/2 : padX + idx * (PW + 16);
          Object.values(pCoords).forEach(prev => {{ if (Math.abs(tx - prev.x) < PW + 12) tx = prev.x + PW + 14; }});
          pCoords[p.id] = {{ x: Math.max(18, tx), y: 18, w: PW, h: PH }};
        }}
      }});

      const allRects = [...Object.values(coords), ...Object.values(pCoords)];
      const svgW = Math.max(640, ...allRects.map(r => r.x + r.w + 40));
      const svgH = Math.max(420, ...allRects.map(r => r.y + r.h + 40));
      return {{ visNodes, es, coords, priors, pCoords, svgW, svgH }};
    }}

    function renderTree() {{
      const svg = document.getElementById('dagSvg');
      const {{ visNodes, es, coords, priors, pCoords, svgW, svgH }} = computeLayout();
      const focus = hoveredId || selectedId;
      const focusSet = ancestorAndDescendantSet(focus);

      svg.setAttribute('width', Math.round(svgW * zoom));
      svg.setAttribute('height', Math.round(svgH * zoom));
      svg.setAttribute('viewBox', `0 0 ${{svgW}} ${{svgH}}`);

      let defs = `<defs>
        <marker id="arr-ok" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto"><path d="M0,1 L9,5 L0,9 z" fill="#10b981"/></marker>
        <marker id="arr-acc" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto"><path d="M0,1 L9,5 L0,9 z" fill="#3b82f6"/></marker>
        <marker id="arr-bad" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto"><path d="M0,1 L9,5 L0,9 z" fill="#ef4444"/></marker>
        <marker id="arr-warn" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto"><path d="M0,1 L9,5 L0,9 z" fill="#f59e0b"/></marker>
        <marker id="arr-prior" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,1 L9,5 L0,9 z" fill="#a855f7"/></marker>
      </defs>`;

      let edgeSvg = '';
      // External prior injection edges
      priors.forEach(p => {{
        const pc = pCoords[p.id];
        (p.linked_nodes || []).forEach(tid => {{
          const tc = coords[tid];
          if (!tc) return;
          let x1, y1, x2, y2, d;
          if (layoutDir === 'TD') {{
            x1 = pc.x + pc.w; y1 = pc.y + pc.h / 2;
            x2 = tc.x; y2 = tc.y + tc.h / 2;
            const mx = (x1 + x2) / 2;
            d = `M${{x1}},${{y1}} C${{mx}},${{y1}} ${{mx}},${{y2}} ${{x2}},${{y2}}`;
          }} else {{
            x1 = pc.x + pc.w / 2; y1 = pc.y + pc.h;
            x2 = tc.x + tc.w / 2; y2 = tc.y;
            const my = (y1 + y2) / 2;
            d = `M${{x1}},${{y1}} C${{x1}},${{my}} ${{x2}},${{my}} ${{x2}},${{y2}}`;
          }}
          const isHi = focusSet && focusSet.has(tid) && focusSet.has('PRIOR:' + p.id);
          const cls = `edge prior-edge ${{focusSet ? (isHi ? 'hi' : 'dim') : ''}}`;
          edgeSvg += `<path d="${{d}}" class="${{cls}}" marker-end="url(#arr-prior)"/>`;
        }});
      }});

      // Decision tree / dataflow edges with cubic Bezier curves + midpoint labels
      const byId = nodeMap();
      es.forEach(e => {{
        const a = coords[e.from], b = coords[e.to];
        if (!a || !b) return;
        const st = byId[e.to].status;
        const marker = st==='live' ? 'arr-ok' : st==='rejected' ? 'arr-bad' : (st==='queued'||st==='next') ? 'arr-warn' : 'arr-acc';
        let x1, y1, x2, y2, mx, my, d;
        if (layoutDir === 'TD') {{
          x1 = a.x + a.w / 2; y1 = a.y + a.h;
          x2 = b.x + b.w / 2; y2 = b.y;
          my = (y1 + y2) / 2; mx = (x1 + x2) / 2;
          d = `M${{x1}},${{y1}} C${{x1}},${{my}} ${{x2}},${{my}} ${{x2}},${{y2}}`;
        }} else {{
          x1 = a.x + a.w; y1 = a.y + a.h / 2;
          x2 = b.x; y2 = b.y + b.h / 2;
          mx = (x1 + x2) / 2; my = (y1 + y2) / 2;
          d = `M${{x1}},${{y1}} C${{mx}},${{y1}} ${{mx}},${{y2}} ${{x2}},${{y2}}`;
        }}
        const isHi = focusSet && focusSet.has(e.from) && focusSet.has(e.to);
        const cls = `edge ${{esc(st)}} ${{focusSet ? (isHi ? 'hi' : 'dim') : ''}}`;
        edgeSvg += `<path d="${{d}}" class="${{cls}}" marker-end="url(#${{marker}})"/>`;
        if (e.label) {{
          const txt = trunc(e.label, 24);
          const lw = Math.max(54, visWidth(txt) * 6.4 + 16);
          const op = focusSet && !isHi ? '0.2' : '0.96';
          edgeSvg += `<g opacity="${{op}}">
            <rect x="${{mx - lw/2}}" y="${{my - 10}}" width="${{lw}}" height="19" rx="9" fill="#111622" stroke="${{statusColor(st)}}" stroke-width="1"/>
            <text x="${{mx}}" y="${{my + 3}}" text-anchor="middle" fill="#dce4f4" font-size="10" font-family="ui-monospace,monospace">${{esc(txt)}}</text>
          </g>`;
        }}
      }});

      // Render External Prior rail nodes
      let priorSvg = '';
      priors.forEach(p => {{
        const c = pCoords[p.id];
        const dim = focusSet && !focusSet.has('PRIOR:' + p.id) ? 'dim' : '';
        priorSvg += `<g class="node-g ${{dim}}" onclick="setTab('priors')">
          <rect class="prior-rect" x="${{c.x}}" y="${{c.y}}" width="${{c.w}}" height="${{c.h}}"/>
          <text x="${{c.x+9}}" y="${{c.y+16}}" fill="#d8b4fe" font-size="10" font-weight="700" font-family="ui-monospace,monospace">${{esc(p.id)}} · ${{esc(p.source_type)}}</text>
          <text x="${{c.x+9}}" y="${{c.y+33}}" fill="#eef2ff" font-size="11" font-weight="600">${{esc(trunc(p.citation, 22))}}</text>
          <text x="${{c.x+9}}" y="${{c.y+45}}" fill="#a78bfa" font-size="9.5" font-family="ui-monospace,monospace">${{esc(p.status)}}</text>
        </g>`;
      }});

      // Render Decision Tree nodes
      let nodeSvg = '';
      visNodes.forEach(n => {{
        const c = coords[n.id];
        const col = statusColor(n.status);
        const dim = focusSet && !focusSet.has(n.id) ? 'dim' : '';
        const sel = n.id === selectedId ? 'sel' : '';
        const m1 = (n.metrics || [])[0] ? trunc(n.metrics[0], 28) : (n.unlock_gate ? '🔒 ' + trunc(n.unlock_gate, 26) : '');
        const strike = n.status === 'rejected' ? 'text-decoration="line-through"' : '';
        nodeSvg += `<g class="node-g ${{esc(n.status)}} ${{sel}} ${{dim}}" onclick="jumpNode('${{esc(n.id)}}')" onmouseenter="hoverNode('${{esc(n.id)}}')" onmouseleave="hoverNode('')">
          <rect class="node-rect" x="${{c.x}}" y="${{c.y}}" width="${{c.w}}" height="${{c.h}}"/>
          <rect x="${{c.x}}" y="${{c.y}}" width="5" height="${{c.h}}" rx="3" fill="${{col}}"/>
          <text x="${{c.x+13}}" y="${{c.y+18}}" fill="#8e9ab2" font-size="10" font-family="ui-monospace,monospace">${{esc(n.id)}} · ${{esc(trunc(n.stage||'', 16))}}</text>
          <text x="${{c.x+c.w-10}}" y="${{c.y+18}}" text-anchor="end" fill="${{col}}" font-size="10" font-weight="700" font-family="ui-monospace,monospace">${{esc(trunc(n.badge||n.status, 14))}}</text>
          <text x="${{c.x+13}}" y="${{c.y+40}}" fill="#eaf0fa" font-size="12.5" font-weight="700" ${{strike}}>${{esc(trunc(n.title, 24))}}</text>
          <text x="${{c.x+13}}" y="${{c.y+58}}" fill="#9aa4b8" font-size="10.5">${{esc(trunc(n.subtitle||'', 30))}}</text>
          <text x="${{c.x+13}}" y="${{c.y+73}}" fill="${{col}}" font-size="10" font-family="ui-monospace,monospace">${{esc(m1)}}</text>
        </g>`;
      }});

      svg.innerHTML = defs + edgeSvg + priorSvg + nodeSvg;
    }}

    function renderHeader() {{
      document.getElementById('projTitle').textContent = DATA.title || '';
      document.getElementById('projSub').textContent = DATA.subtitle || '';
      document.getElementById('updatedAt').textContent = 'Updated: ' + (DATA.updated_at || '-');
      document.getElementById('cnt-rej').textContent = (DATA.conditional_rejections || []).length;
      document.getElementById('cnt-priors').textContent = (DATA.external_priors || []).length;

      const dirs = DATA.north_star_directives || [];
      const nb = document.getElementById('northBox');
      if (dirs.length) {{
        nb.classList.remove('hidden');
        nb.innerHTML = '<b>北极星红线：</b> ' + dirs.map(d =>
          `<span class="chip" style="margin-right:4px;">${{esc(d.id)}}</span>${{esc(d.rule)}}`
        ).join(' &nbsp;|&nbsp; ');
      }}
      const strip = document.getElementById('clusterStrip');
      strip.innerHTML = (DATA.live_cluster || []).map(c => {{
        const pct = c.total ? Math.min(100, Math.round((c.step / c.total) * 100)) : 100;
        return `<div class="track">
          <div class="row"><strong style="font-family:var(--mono)">${{esc(c.host)}}</strong><span class="pill ${{c.status==='LIVE'?'live':'done'}}">${{esc(c.status)}}</span></div>
          <div style="margin-top:3px;font-weight:600">${{esc(c.job)}}</div>
          <div class="bar"><div style="width:${{pct}}%"></div></div>
          <div class="row sub" style="font-family:var(--mono)"><span>${{c.step}}/${{c.total}} (${{pct}}%)</span><span>${{esc(c.eta||'')}}</span></div>
          <div class="sub" style="margin-top:3px;font-family:var(--mono);color:var(--fg)">${{esc(c.metric||'')}}</div>
        </div>`;
      }}).join('');
    }}

    function renderInspector() {{
      const n = allNodes().find(x => x.id === selectedId) || allNodes()[0];
      const el = document.getElementById('inspector');
      if (!n) {{ el.innerHTML = '<p class="sub">暂无节点</p>'; return; }}
      const parents = (n.parents || []).map(pid => `<button class="link-btn" onclick="jumpNode('${{esc(pid)}}')">← ${{esc(pid)}}</button>`).join('');
      const deltas = n.anchor_deltas ? Object.entries(n.anchor_deltas).map(([k,v]) => `<span class="chip">${{esc(k)}}: ${{esc(v)}}</span>`).join('') : '';
      const priors = (n.prior_refs || []).map(pid => `<button class="link-btn prior" onclick="setTab('priors')">Prior: ${{esc(pid)}}</button>`).join('');
      const rejs = (n.rejection_refs || []).map(rid => `<button class="link-btn rej" onclick="setTab('rej')">Rejection: ${{esc(rid)}}</button>`).join('');
      el.innerHTML = `
        <div class="row"><span class="sub" style="font-family:var(--mono)">${{esc(n.id)}} · ${{esc(n.stage||'')}}</span><span class="pill ${{esc(n.status)}}">${{esc(n.badge||n.status)}}</span></div>
        <h2 class="title" style="margin-top:6px;">${{esc(n.title)}}</h2>
        <p class="sub">${{esc(n.subtitle||'')}}</p>
        ${{parents ? `<div class="kv"><b>父节点（因果上游）</b><div>${{parents}}</div></div>` : ''}}
        ${{n.edge_label ? `<div class="kv"><b>分岔原因</b><div class="box" style="font-family:var(--mono)">${{esc(n.edge_label)}}</div></div>` : ''}}
        ${{n.hypothesis ? `<div class="kv"><b>事前假设 / 止损门控</b><div class="box">${{esc(n.hypothesis)}}</div></div>` : ''}}
        ${{n.rationale ? `<div class="kv"><b>根因分析与决策依据</b><div class="box">${{esc(n.rationale)}}</div></div>` : ''}}
        ${{n.unlock_gate ? `<div class="kv"><b>下阶段解锁门控</b><div class="box">${{esc(n.unlock_gate)}}</div></div>` : ''}}
        ${{(n.metrics||[]).length ? `<div class="kv"><b>实测指标</b><div class="chips">${{n.metrics.map(m => `<span class="chip">${{esc(m)}}</span>`).join('')}}</div></div>` : ''}}
        ${{deltas ? `<div class="kv"><b>回归锚点 Δ（vs 上一冠军）</b><div class="chips">${{deltas}}</div></div>` : ''}}
        ${{n.review_gate ? `<div class="kv"><b>外部对抗审校记录</b><div class="box" style="font-family:var(--mono)">${{esc(n.review_gate)}}</div></div>` : ''}}
        ${{(priors || rejs) ? `<div class="kv"><b>外部经验与条件化否决</b><div>${{priors}}${{rejs}}</div></div>` : ''}}
        ${{(n.outputs||[]).length ? `<div class="kv"><b>产物 / 权重 / 接触表</b><div class="box" style="font-family:var(--mono)">${{n.outputs.map(esc).join('<br>')}}</div></div>` : ''}}
      `;
    }}

    function renderRejections() {{
      const list = DATA.conditional_rejections || [];
      document.getElementById('view-rej').innerHTML = `
        <h2 class="title">条件化否决与重启条件（禁止无前提一刀切拉黑）</h2>
        <p class="sub">每条均锁定当时的完整实验前提与底座 Setting；一旦 Reopen If 条件满足，必须允许重新评估该候选方案。</p>
        <div class="grid2">
          ${{list.map(r => `
            <div class="box" style="border-color:var(--bad);">
              <div class="row"><span class="chip">${{esc(r.id)}}</span><span class="pill rejected">条件化挂起/否决</span></div>
              <div style="font-size:14px;font-weight:700;margin:6px 0;">${{esc(r.title)}}</div>
              <div class="kv"><b>失败现象与证据</b><div class="box">${{esc(r.what_failed)}}</div></div>
              <div class="kv"><b>当时完整前提与 Setting</b><div class="box">${{esc(r.exact_setting)}}</div></div>
              <div class="kv"><b>机制级根因</b><div class="box">${{esc(r.root_cause)}}</div></div>
              <div class="kv"><b style="color:var(--ok)">重启解锁条件（REOPEN IF）</b><div class="box reopen">${{esc(r.reopen_if)}}</div></div>
              ${{(r.linked_nodes||[]).length ? `<div class="kv"><b>关联树节点</b><div>${{r.linked_nodes.map(id => `<button class="link-btn" onclick="jumpNode('${{esc(id)}}', true)">${{esc(id)}}</button>`).join('')}}</div></div>` : ''}}
            </div>
          `).join('') || '<p class="sub">暂无记录。</p>'}}
        </div>`;
    }}

    function renderPriors() {{
      const all = DATA.external_priors || [];
      const filtered = priorTypeFilter === 'all' ? all : all.filter(p => p.source_type === priorTypeFilter);
      const types = ['all','paper','survey','codebase','peer_sync','user_insight'];
      document.getElementById('view-priors').innerHTML = `
        <div class="row">
          <div>
            <h2 class="title">外部素材、论文、Codebase 与跨团队经验库</h2>
            <p class="sub">每条均标注精确来源出处、提炼机制、适用边界与采纳状态，并与决策树节点双向互链。</p>
          </div>
          <div class="tabs">${{types.map(t => `<button class="btn ${{priorTypeFilter===t?'active':''}}" onclick="setPriorFilter('${{t}}')">${{t}}</button>`).join('')}}</div>
        </div>
        <table>
          <thead><tr><th>ID / 类型</th><th>状态</th><th>精确出处（Citation）</th><th>核心机制与适用边界</th><th>注入节点</th></tr></thead>
          <tbody>
            ${{filtered.map(p => `<tr>
              <td style="font-family:var(--mono);white-space:nowrap;"><strong>${{esc(p.id)}}</strong><br><span class="chip">${{esc(p.source_type)}}</span></td>
              <td><span class="pill ${{p.status==='adopted'?'live':p.status==='adapted'?'promoted':p.status==='queued'?'next':'queued'}}">${{esc(p.status)}}</span></td>
              <td style="font-family:var(--mono);font-size:11.5px;">${{esc(p.citation)}}</td>
              <td><div>${{esc(p.takeaway)}}</div><div class="sub" style="margin-top:4px;">适用边界：${{esc(p.applicability)}}</div></td>
              <td>${{(p.linked_nodes||[]).map(id => `<button class="link-btn" onclick="jumpNode('${{esc(id)}}', true)">${{esc(id)}}</button>`).join('') || '-'}}</td>
            </tr>`).join('') || '<tr><td colspan="5" class="sub">暂无记录。</td></tr>'}}
          </tbody>
        </table>`;
    }}

    function renderEval() {{
      const ec = DATA.eval_contract || {{}};
      const anchors = DATA.regression_anchors || [];
      const bs = ec.blindspots || [];
      document.getElementById('view-eval').innerHTML = `
        <h2 class="title">可信评测契约 &amp; 黄金回归锚点</h2>
        <div class="kv"><b>评测摘要</b><div class="box">${{esc(ec.summary||'-')}}</div></div>
        <div class="kv"><b>硬门控指标</b><div class="chips">${{(ec.hard_gates||[]).map(g => `<span class="chip">${{esc(g)}}</span>`).join('') || '-'}}</div></div>
        <div class="kv"><b>肉眼审片与对比拼图规范</b><div class="box">${{esc(ec.visual_protocol||'-')}}</div></div>
        <div class="kv"><b>黄金回归锚点</b>
          <table><thead><tr><th>ID</th><th>锚点题</th><th>当前冠军基线</th><th>说明</th></tr></thead><tbody>
            ${{anchors.map(a => `<tr><td style="font-family:var(--mono)">${{esc(a.id)}}</td><td>${{esc(a.name)}}</td><td style="font-family:var(--mono)">${{esc(a.best)}}</td><td class="sub">${{esc(a.note||'')}}</td></tr>`).join('') || '<tr><td colspan="4" class="sub">暂无锚点。</td></tr>'}}
          </tbody></table>
        </div>
        <div class="kv"><b>已抓出并修复的评测盲区</b>
          <table><thead><tr><th>ID</th><th>盲区现象</th><th>评测升级方案</th></tr></thead><tbody>
            ${{bs.map(b => `<tr><td style="font-family:var(--mono)">${{esc(b.id)}}</td><td>${{esc(b.issue)}}</td><td>${{esc(b.upgrade)}}</td></tr>`).join('') || '<tr><td colspan="3" class="sub">暂无盲区记录。</td></tr>'}}
          </tbody></table>
        </div>`;
    }}

    function setTab(t) {{
      currentTab = t;
      ['flow','rej','priors','eval'].forEach(k => {{
        document.getElementById('view-' + k).classList.toggle('hidden', k !== t);
        document.getElementById('tab-' + k).classList.toggle('active', k === t);
      }});
    }}
    function setDir(d) {{
      layoutDir = d;
      ['TD','LR'].forEach(k => document.getElementById('dir-' + k).classList.toggle('active', k === d));
      renderTree();
    }}
    function togglePriors() {{
      showPriors = !showPriors;
      document.getElementById('btn-priors').classList.toggle('active', showPriors);
      renderTree();
    }}
    function setFilter(f) {{
      treeFilter = f;
      ['all','spine'].forEach(k => document.getElementById('flt-' + k).classList.toggle('active', k === f));
      renderTree();
    }}
    function setPriorFilter(t) {{ priorTypeFilter = t; renderPriors(); }}
    function zoomBy(delta) {{ zoom = Math.max(0.6, Math.min(1.8, +(zoom + delta).toFixed(2))); renderTree(); }}
    function resetZoom() {{ zoom = 1.0; renderTree(); }}
    function hoverNode(id) {{ hoveredId = id; renderTree(); }}
    function jumpNode(id, switchToFlow = false) {{
      selectedId = id;
      if (switchToFlow) setTab('flow');
      renderTree();
      renderInspector();
    }}

    renderHeader(); renderTree(); renderInspector(); renderRejections(); renderPriors(); renderEval();
  </script>
</body>
</html>
"""


def apply_patch(graph: dict[str, Any], op: str, payload: dict[str, Any]) -> None:
    graph["updated_at"] = now_iso()
    if op == "add_directive":
        dirs = graph.setdefault("north_star_directives", [])
        dirs[:] = [d for d in dirs if d.get("id") != payload.get("id")]
        dirs.append(payload)
    elif op == "upsert_cluster":
        cl = graph.setdefault("live_cluster", [])
        for i, item in enumerate(cl):
            if item.get("host") == payload.get("host"):
                cl[i] = payload
                return
        cl.append(payload)
    elif op == "add_layer":
        graph.setdefault("layers", []).append(payload)
    elif op == "upsert_node":
        layer_idx = int(payload.pop("layer_index", -1))
        layers = graph.setdefault("layers", [])
        if not layers:
            raise ValueError("No layers exist; run add_layer first.")
        target_layer = layers[layer_idx]
        nodes = target_layer.setdefault("nodes", [])
        for i, n in enumerate(nodes):
            if n.get("id") == payload.get("id"):
                nodes[i] = payload
                return
        nodes.append(payload)
    elif op == "add_rejection":
        rejs = graph.setdefault("conditional_rejections", [])
        rejs[:] = [r for r in rejs if r.get("id") != payload.get("id")]
        rejs.append(payload)
    elif op == "add_prior":
        priors = graph.setdefault("external_priors", [])
        priors[:] = [p for p in priors if p.get("id") != payload.get("id")]
        priors.append(payload)
    elif op == "add_anchor":
        anc = graph.setdefault("regression_anchors", [])
        anc[:] = [a for a in anc if a.get("id") != payload.get("id")]
        anc.append(payload)
    elif op == "add_blindspot":
        bs = graph.setdefault("eval_contract", {}).setdefault("blindspots", [])
        bs[:] = [b for b in bs if b.get("id") != payload.get("id")]
        bs.append(payload)
    elif op == "set_eval_contract":
        ec = graph.setdefault("eval_contract", {})
        ec.update(payload)
    else:
        raise ValueError(f"Unsupported patch op: {op!r}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Auto-Research Decision Tree & Dataflow CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init")
    p_init.add_argument("graph_json", type=Path)
    p_init.add_argument("--title", required=True)
    p_init.add_argument("--subtitle", default="")

    p_val = sub.add_parser("validate")
    p_val.add_argument("graph_json", type=Path)

    p_sum = sub.add_parser("summary")
    p_sum.add_argument("graph_json", type=Path)

    p_ren = sub.add_parser("render")
    p_ren.add_argument("graph_json", type=Path)
    p_ren.add_argument("--html", type=Path)
    p_ren.add_argument("--md", type=Path)

    p_pat = sub.add_parser("patch")
    p_pat.add_argument("graph_json", type=Path)
    p_pat.add_argument("--op", required=True)
    p_pat.add_argument("--data", required=True, help="JSON object string or @path/to/file.json")
    p_pat.add_argument("--render-html", type=Path)
    p_pat.add_argument("--render-md", type=Path)

    args = ap.parse_args(argv)

    if args.cmd == "init":
        args.graph_json.parent.mkdir(parents=True, exist_ok=True)
        g = empty_graph(args.title, args.subtitle)
        args.graph_json.write_text(json.dumps(g, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Initialized {args.graph_json}")
        return 0

    graph = json.loads(args.graph_json.read_text(encoding="utf-8"))

    if args.cmd == "summary":
        print(build_summary(graph), end="")
        return 0

    if args.cmd == "validate":
        errs = validate_graph(graph)
        if errs:
            for e in errs:
                print(f"ERROR: {e}", file=sys.stderr)
            return 1
        print(f"OK: {args.graph_json} valid.")
        return 0

    if args.cmd == "patch":
        raw = Path(args.data[1:]).read_text(encoding="utf-8") if args.data.startswith("@") else args.data
        payload = json.loads(raw)
        apply_patch(graph, args.op, payload)
        errs = validate_graph(graph)
        if errs:
            for e in errs:
                print(f"ERROR: {e}", file=sys.stderr)
            return 1
        args.graph_json.write_text(json.dumps(graph, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if args.render_html:
            args.render_html.parent.mkdir(parents=True, exist_ok=True)
            args.render_html.write_text(render_html(graph), encoding="utf-8")
        if args.render_md:
            args.render_md.parent.mkdir(parents=True, exist_ok=True)
            args.render_md.write_text(render_markdown(graph), encoding="utf-8")
        print(f"Patched ({args.op}) & validated {args.graph_json}")
        return 0

    if args.cmd == "render":
        errs = validate_graph(graph)
        if errs:
            for e in errs:
                print(f"ERROR: {e}", file=sys.stderr)
            return 1
        if args.html:
            args.html.parent.mkdir(parents=True, exist_ok=True)
            args.html.write_text(render_html(graph), encoding="utf-8")
        if args.md:
            args.md.parent.mkdir(parents=True, exist_ok=True)
            args.md.write_text(render_markdown(graph), encoding="utf-8")
        print("Rendered successfully.")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
