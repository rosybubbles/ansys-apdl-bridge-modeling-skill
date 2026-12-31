"""Shared helpers for the Atlas knowledge-graph source modules."""
from __future__ import annotations

GROUPS = {
    "domain": {"en": "Workflow & domain", "zh": "工作流与领域", "color": "#8b5cf6"},
    "typology": {"en": "Bridge typologies", "zh": "桥型", "color": "#2563eb"},
    "component": {"en": "Components & boundaries", "zh": "构件与边界", "color": "#0891b2"},
    "element": {"en": "Elements", "zh": "单元", "color": "#059669"},
    "section": {"en": "Sections", "zh": "截面", "color": "#16a34a"},
    "material": {"en": "Materials", "zh": "材料", "color": "#65a30d"},
    "analysis": {"en": "Analysis types", "zh": "分析类型", "color": "#d97706"},
    "pitfall": {"en": "Verified pitfalls", "zh": "已验证坑点", "color": "#dc2626"},
    "template": {"en": "Verified templates", "zh": "已验证模板", "color": "#db2777"},
    "evidence": {"en": "Evidence & sources", "zh": "证据与文献", "color": "#475569"},
}

EDGE_TYPES = {
    "uses": {"en": "uses", "zh": "使用"},
    "requires": {"en": "requires", "zh": "需要"},
    "verified_by": {"en": "verified by", "zh": "由…验证"},
    "documents": {"en": "documented in", "zh": "记载于"},
    "has_pitfall": {"en": "known pitfall", "zh": "已知坑点"},
    "alternative_to": {"en": "alternative to", "zh": "可替代"},
    "part_of": {"en": "part of", "zh": "属于"},
    "contrasts_with": {"en": "contrasts with", "zh": "对比"},
    "mitigated_by": {"en": "mitigated by", "zh": "由…规避"},
    "supported_by": {"en": "supported by", "zh": "证据来源"},
    "links_to": {"en": "related", "zh": "相关"},
}


def N(node_id, ntype, en, zh, sen, szh, den, dzh, refs=(), templates=(), tags=(), extra=None):
    node = {
        "id": node_id,
        "type": ntype,
        "group": ntype,
        "label": {"en": en, "zh": zh},
        "summary": {"en": sen, "zh": szh},
        "detail": {"en": den, "zh": dzh},
        "tags": list(tags),
        "refs": list(refs),
        "templates": list(templates),
    }
    if extra:
        node.update(extra)
    return node


def L(src, dst, kind, note_en="", note_zh=""):
    return {"source": src, "target": dst, "type": kind,
            "note": {"en": note_en, "zh": note_zh}}
