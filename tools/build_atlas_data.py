#!/usr/bin/env python3
"""Assemble atlas/data/knowledge_graph.json from the Atlas source modules.

Steps:
  1. merge nodes and edges from tools/atlas_kg_*.py
  2. create a node for every referenced document (SKILL.md, references/*.md)
  3. drop dangling edges and duplicates
  4. compute a deterministic 3D layout (group clusters + force refinement)
  5. attach up to six related bibliography records per node
  6. write the JSON consumed by the Atlas application

Run from anywhere:
    python tools/build_atlas_data.py
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import atlas_kg_model as model  # noqa: E402
import atlas_kg_core as core  # noqa: E402
import atlas_kg_typologies as typo  # noqa: E402
import atlas_kg_analysis as ana  # noqa: E402
import atlas_kg_pitfalls as pit  # noqa: E402

OUT = ROOT / "atlas" / "data" / "knowledge_graph.json"
SOURCES = ROOT / "atlas" / "data" / "sources.json"

REF_TITLES = {
    "SKILL.md": ("Skill entry point", "技能入口说明"),
    "references/01_workflow_and_drawing_intake.md": ("Workflow and drawing intake", "工作流与图纸读取"),
    "references/02_apdl_foundations.md": ("APDL foundations", "APDL 基础"),
    "references/03_elements_and_sections.md": ("Elements, sections and materials", "单元、截面与材料"),
    "references/04_bridge_typologies.md": ("Bridge typologies", "桥型建模配方"),
    "references/05_loads_analysis_fields.md": ("Loads, analysis types and fields", "荷载、分析类型与物理场"),
    "references/06_connections_bearings_boundaries.md": ("Connections, bearings and boundaries", "连接、支座与边界"),
    "references/07_verification_and_pitfalls.md": ("Verification and pitfalls", "验证与坑点"),
    "references/08_command_cards.md": ("Verified command cards", "已验证命令卡片"),
    "references/09_evidence_and_sources.md": ("Evidence and sources", "证据与文献来源"),
    "scripts/model_qa.py": ("scripts/model_qa.py - BridgeSpec QA gate", "scripts/model_qa.py - BridgeSpec 质量门"),
    "scripts/apdl_guard.py": ("scripts/apdl_guard.py - static APDL linter", "scripts/apdl_guard.py - APDL 静态检查器"),
    "scripts/run_ansys_check.py": ("scripts/run_ansys_check.py - solver verification", "scripts/run_ansys_check.py - 求解器验证脚本"),
    "assets/schemas/bridge_spec.example.json": ("bridge_spec.example.json - worked example", "bridge_spec.example.json - 示例参数表"),
    "sources/source_stats.json": ("source_stats.json - bibliography statistics", "source_stats.json - 文献统计"),
    "sources/sources.bib": ("sources.bib - BibTeX bibliography", "sources.bib - BibTeX 书目"),
}


def merge():
    nodes, edges = [], []
    seen = set()
    for mod in (core, typo, ana, pit):
        for n in mod.NODES:
            if n["id"] in seen:
                raise SystemExit(f"duplicate node id: {n['id']}")
            seen.add(n["id"])
            nodes.append(n)
        edges.extend(mod.EDGES)
    return nodes, edges


def add_reference_nodes(nodes, edges):
    refs = sorted({r for n in nodes for r in n.get("refs", [])})
    for ref in refs:
        en, zh = REF_TITLES.get(ref, (Path(ref).stem.replace("_", " "), Path(ref).stem.replace("_", " ")))
        node = model.N(ref, "reference",
                       en, zh,
                       f"Project document: {ref}",
                       f"项目文档：{ref}",
                       f"Source document shipped in the skill package at {ref}. The graph links every concept that cites it.",
                       f"随技能包发布的源文档，路径为 {ref}。图谱把所有引用它的概念节点连接到本节点。",
                       [ref], tags=["reference"])
        node["group"] = "domain"
        node["type"] = "reference"
        nodes.append(node)
    for n in nodes:
        for ref in n.get("refs", []):
            if ref != n["id"]:
                edges.append(model.L(n["id"], ref, "documents"))
    # dedupe
    out, seen = [], set()
    for e in edges:
        key = (e["source"], e["target"], e["type"])
        if key in seen:
            continue
        seen.add(key)
        out.append(e)
    return nodes, out


def layout(nodes, edges):
    rnd = random.Random(20261231)
    groups = list(model.GROUPS.keys())
    centers = {}
    g = len(groups)
    for i, grp in enumerate(groups):
        # Fibonacci sphere cluster centres
        phi = math.acos(1 - 2 * (i + 0.5) / g)
        theta = math.pi * (1 + 5 ** 0.5) * i
        r = 55.0
        centers[grp] = (r * math.sin(phi) * math.cos(theta), r * math.cos(phi) * 0.85, r * math.sin(phi) * math.sin(theta))

    pos = {}
    for n in nodes:
        cx, cy, cz = centers.get(n["group"], (0, 0, 0))
        pos[n["id"]] = [cx + rnd.gauss(0, 7), cy + rnd.gauss(0, 7), cz + rnd.gauss(0, 7)]

    ids = [n["id"] for n in nodes]
    idx = {nid: i for i, nid in enumerate(ids)}
    adj = [[] for _ in ids]
    for e in edges:
        if e["source"] in idx and e["target"] in idx:
            a, b = idx[e["source"]], idx[e["target"]]
            adj[a].append(b)
            adj[b].append(a)

    n = len(ids)
    k = 16.0
    temp = 8.0
    for it in range(260):
        disp = [[0.0, 0.0, 0.0] for _ in range(n)]
        for i in range(n):
            xi, yi, zi = pos[ids[i]]
            for j in range(i + 1, n):
                xj, yj, zj = pos[ids[j]]
                dx, dy, dz = xi - xj, yi - yj, zi - zj
                d2 = dx * dx + dy * dy + dz * dz + 0.01
                d = math.sqrt(d2)
                f = k * k / d2
                # cap repulsion to avoid explosions
                f = min(f, 40.0)
                ux, uy, uz = dx / d * f, dy / d * f, dz / d * f
                disp[i][0] += ux; disp[i][1] += uy; disp[i][2] += uz
                disp[j][0] -= ux; disp[j][1] -= uy; disp[j][2] -= uz
        for i in range(n):
            xi, yi, zi = pos[ids[i]]
            for j in adj[i]:
                xj, yj, zj = pos[ids[j]]
                dx, dy, dz = xj - xi, yj - yi, zj - zi
                d = math.sqrt(dx * dx + dy * dy + dz * dz) + 0.01
                f = d * d / k * 0.08
                disp[i][0] += dx / d * f; disp[i][1] += dy / d * f; disp[i][2] += dz / d * f
            cx, cy, cz = centers.get(nodes[i]["group"], (0, 0, 0))
            disp[i][0] += (cx - xi) * 0.035
            disp[i][1] += (cy - yi) * 0.035
            disp[i][2] += (cz - zi) * 0.035
        for i in range(n):
            dx, dy, dz = disp[i]
            d = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
            step = min(d, temp)
            p = pos[ids[i]]
            p[0] += dx / d * step
            p[1] += dy / d * step
            p[2] += dz / d * step
        temp = max(0.6, temp * 0.985)

    for nid, p in pos.items():
        nodes[ids.index(nid)]["pos"] = [round(c, 2) for c in p]
    return nodes


STOP = {"the", "and", "for", "with", "from", "into", "that", "this", "are", "not", "its", "their", "when", "only", "must", "before", "after", "under", "over", "than", "then", "use", "used", "using", "each", "per", "can", "may", "all", "any", "one", "two", "three", "first", "second", "third", "model", "models", "bridge", "bridges", "apdl", "ansys"}


def keywords(node):
    """Distinctive words from the English label and summary only.

    Tags such as "syntax" or "loop" are too generic for bibliography matching and
    are deliberately excluded.
    """
    text = node["label"]["en"] + " " + node["summary"]["en"]
    words = re.findall(r"[a-z][a-z0-9\-]{4,}", text.lower())
    out = []
    for w in words:
        w = w.strip("-")
        if w in STOP or w in out or len(w) < 5:
            continue
        out.append(w)
    return out[:6]


def attach_sources(nodes):
    if not SOURCES.exists():
        return {}
    srcs = json.loads(SOURCES.read_text(encoding="utf-8"))
    hay = []
    for s in srcs:
        hay.append((s.get("uid"), (s.get("title") or "").lower(), ((s.get("abstract") or "") + " " + (s.get("topic") or "")).lower()))
    attached = {}
    for node in nodes:
        # Templates, reference documents and pitfalls are backed by the project's own
        # solver records, so bibliography matching is skipped for them.
        if node["type"] in {"template", "reference", "pitfall"}:
            continue
        kws = keywords(node)
        scored = []
        for uid, title, body in hay:
            score = 0
            for w in kws:
                if w in title:
                    score += 4
                elif w in body:
                    score += 1
            if score >= 4:
                scored.append((score, uid))
        scored.sort(key=lambda t: (-t[0], t[1]))
        picked = [uid for _, uid in scored[:6]]
        if picked:
            node["sources"] = picked
            attached[node["id"]] = len(picked)
    return attached


def main() -> int:
    nodes, edges = merge()
    nodes, edges = add_reference_nodes(nodes, edges)
    ids = {n["id"] for n in nodes}
    edges = [e for e in edges if e["source"] in ids and e["target"] in ids]
    nodes = layout(nodes, edges)
    attached = attach_sources(nodes)

    by_group = {}
    for n in nodes:
        by_group[n["group"]] = by_group.get(n["group"], 0) + 1
    by_edge = {}
    for e in edges:
        by_edge[e["type"]] = by_edge.get(e["type"], 0) + 1

    kg = {
        "schema": "atlas_kg/1.0",
        "meta": {
            "title": {"en": "APDL Bridge Modeling Atlas", "zh": "APDL 桥梁建模知识图谱"},
            "subtitle": {"en": "ANSYS Mechanical APDL bridge modelling knowledge, verified against ANSYS 18.0",
                         "zh": "经 ANSYS 18.0 实测验证的 ANSYS Mechanical APDL 桥梁建模知识"},
            "nodes": len(nodes),
            "edges": len(edges),
            "groups": model.GROUPS,
            "edge_types": model.EDGE_TYPES,
            "node_types": {
                "domain": {"en": "Workflow & domain", "zh": "工作流与领域"},
                "reference": {"en": "Project document", "zh": "项目文档"},
                "typology": {"en": "Bridge typology", "zh": "桥型"},
                "component": {"en": "Component / boundary", "zh": "构件 / 边界"},
                "element": {"en": "Element", "zh": "单元"},
                "section": {"en": "Section", "zh": "截面"},
                "material": {"en": "Material", "zh": "材料"},
                "analysis": {"en": "Analysis type", "zh": "分析类型"},
                "pitfall": {"en": "Verified pitfall", "zh": "已验证坑点"},
                "template": {"en": "Verified template", "zh": "已验证模板"},
                "evidence": {"en": "Evidence source", "zh": "证据来源"},
            },
        },
        "nodes": nodes,
        "edges": edges,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(kg, ensure_ascii=False, indent=1), encoding="utf-8")
    # JS wrappers so the atlas works from file:// without fetch/CORS issues.
    (OUT.parent / "knowledge_graph.js").write_text(
        "window.ATLAS_KG = " + json.dumps(kg, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    src = json.loads(SOURCES.read_text(encoding="utf-8")) if SOURCES.exists() else []
    (OUT.parent / "sources.js").write_text(
        "window.ATLAS_SOURCES = " + json.dumps(src, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    print(f"nodes={len(nodes)} edges={len(edges)} bytes={OUT.stat().st_size}")
    print("groups:", json.dumps(by_group, ensure_ascii=False))
    print("edge types:", json.dumps(by_edge, ensure_ascii=False))
    print(f"nodes with attached sources: {len(attached)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
