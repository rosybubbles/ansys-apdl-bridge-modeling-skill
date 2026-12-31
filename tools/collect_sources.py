#!/usr/bin/env python3
"""Collect a verifiable bridge / ANSYS APDL bibliography from OpenAlex.

The script caches each API response, removes duplicates, keeps only records
that pass a transparent relevance gate, and writes JSONL / CSV / BibTeX / RIS.
It never downloads or redistributes copyrighted full text.
"""
from __future__ import annotations

import csv
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "sources" / "cache"
OUT = ROOT / "sources"
API = "https://api.openalex.org/works"
MAILTO = "ansys-apdl-bridge-atlas@users.noreply.github.com"

QUERIES = [
    ("apdl_core", "ANSYS APDL bridge finite element modeling"),
    ("ansys_bridge", "ANSYS bridge finite element analysis"),
    ("parametric", "parametric finite element model bridge APDL"),
    ("cable_stayed", "cable-stayed bridge finite element modeling"),
    ("cable_stayed_apdl", "ANSYS APDL cable-stayed bridge"),
    ("suspension", "suspension bridge finite element modeling"),
    ("arch", "arch bridge finite element analysis"),
    ("girder", "girder bridge finite element model"),
    ("box_girder", "box girder bridge finite element analysis"),
    ("composite", "steel-concrete composite bridge finite element"),
    ("prestressed", "prestressed concrete bridge finite element model"),
    ("truss", "truss bridge finite element analysis"),
    ("rigid_frame", "rigid frame bridge finite element"),
    ("slab_bridge", "slab bridge finite element modeling"),
    ("skew_curved", "skew curved bridge finite element analysis"),
    ("railway", "railway bridge finite element model"),
    ("moving_load", "bridge moving load vehicle bridge interaction finite element"),
    ("modal", "bridge modal analysis finite element model updating"),
    ("seismic", "bridge seismic response finite element model"),
    ("buckling", "bridge buckling stability finite element analysis"),
    ("wind", "bridge wind-induced vibration finite element analysis"),
    ("thermal", "bridge thermal response finite element analysis"),
    ("staged", "bridge construction stage finite element analysis"),
    ("bearing", "bridge bearing finite element modeling"),
    ("soil", "bridge soil structure interaction finite element"),
    ("fatigue", "bridge fatigue finite element analysis"),
    ("cable_force", "cable force identification bridge finite element"),
    ("optimization", "bridge optimization ANSYS APDL"),
    ("contact", "bridge contact nonlinear finite element analysis"),
    ("damage", "bridge damage identification finite element model"),
    ("monitoring", "bridge structural health monitoring finite element model"),
    ("concrete_model", "concrete bridge nonlinear finite element modeling"),
    ("steel_model", "steel bridge nonlinear finite element modeling"),
    ("influence", "bridge influence line finite element"),
    ("dynamic", "bridge dynamic analysis finite element ANSYS"),
    ("model_updating", "bridge finite element model updating"),
    ("earthquake", "bridge earthquake response analysis"),
    ("flood", "bridge scour flood finite element"),
    ("construction", "bridge incremental launching finite element"),
    ("cable", "bridge cable sag effect finite element"),
    ("apdl_general", "ANSYS parametric design language APDL finite element"),
    ("shell_beam", "bridge deck shell beam element model"),
    ("grillage", "bridge grillage analysis model"),
    ("pedestrian", "pedestrian bridge vibration finite element"),
    ("long_span", "long span bridge finite element model"),
    ("high_speed_rail", "high-speed railway bridge dynamic finite element"),
    ("pile", "bridge pile foundation finite element model"),
    ("pier", "bridge pier finite element model"),
    ("abutment", "bridge abutment finite element analysis"),
    ("expansion_joint", "bridge expansion joint finite element"),
]

SELECT = ",".join(
    [
        "id",
        "doi",
        "title",
        "display_name",
        "publication_year",
        "publication_date",
        "type",
        "language",
        "cited_by_count",
        "authorships",
        "primary_location",
        "open_access",
        "best_oa_location",
        "abstract_inverted_index",
        "primary_topic",
        "keywords",
        "referenced_works_count",
        "is_retracted",
    ]
)

BRIDGE_TERMS = [
    "bridge", "viaduct", "flyover", "overpass", "girder", "cable-stayed",
    "cable stayed", "suspension bridge", "arch bridge", "box girder", "deck",
    "pylon", "bridge pier", "abutment", "stay cable", "hanger", "viaduct",
]
MODEL_TERMS = [
    "finite element", "ansys", "apdl", "fe model", "fe analysis", "numerical model",
    "numerical simulation", "modeling", "modelling", "simulation", "analysis",
    "dynamic", "modal", "seismic", "earthquake", "buckling", "stability", "vibration",
    "moving load", "vehicle", "load", "stress", "monitoring", "damage", "optimization",
    "optimisation", "updating", "thermal", "wind", "fatigue", "bearing", "cable force",
    "contact", "nonlinear", "non-linear", "influence line", "grillage", "shell",
]


def reconstruct_abstract(inv: dict[str, list[int]] | None) -> str:
    if not inv:
        return ""
    positions: list[tuple[int, str]] = []
    for word, idxs in inv.items():
        for idx in idxs:
            positions.append((idx, word))
    positions.sort()
    return " ".join(w for _, w in positions)


def fetch_query(slug: str, query: str, per_page: int = 200) -> list[dict[str, Any]]:
    CACHE.mkdir(parents=True, exist_ok=True)
    cache_file = CACHE / f"{slug}.json"
    if cache_file.exists():
        data = json.loads(cache_file.read_text(encoding="utf-8"))
        if data.get("results"):
            return data["results"]
    params = {
        "search": query,
        "per-page": per_page,
        "select": SELECT,
        "mailto": MAILTO,
    }
    last_err = None
    for attempt in range(4):
        try:
            r = requests.get(API, params=params, timeout=60)
            if r.status_code == 200:
                data = r.json()
                cache_file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
                time.sleep(0.15)
                return data.get("results", [])
            last_err = f"HTTP {r.status_code}: {r.text[:160]}"
            if r.status_code == 429:
                time.sleep(4 * (attempt + 1))
            else:
                break
        except Exception as exc:  # noqa: BLE001
            last_err = str(exc)
            time.sleep(2 * (attempt + 1))
    print(f"[warn] {slug}: {last_err}", file=sys.stderr)
    return []


def relevance(title: str, abstract: str) -> tuple[bool, float]:
    text = f"{title} {abstract}".lower()
    title_l = title.lower()
    bridge_hit = any(t in text for t in BRIDGE_TERMS)
    model_hit = any(t in text for t in MODEL_TERMS)
    if not (bridge_hit and model_hit):
        return False, 0.0
    score = 0.0
    if any(t in title_l for t in BRIDGE_TERMS):
        score += 2.0
    if any(t in text for t in ["ansys", "apdl"]):
        score += 3.0
    if any(t in text for t in ["finite element", "fe model", "numerical model", "numerical simulation"]):
        score += 1.5
    if any(t in title_l for t in ["model", "modeling", "modelling", "finite element", "ansys", "apdl", "simulation"]):
        score += 1.0
    if any(t in text for t in ["cable-stayed", "suspension", "arch bridge", "box girder", "composite", "prestressed", "moving load", "seismic", "buckling", "soil-structure", "model updating", "staged construction"]):
        score += 1.0
    return True, round(score, 2)


def norm_doi(doi: str | None) -> str:
    if not doi:
        return ""
    return doi.lower().replace("https://doi.org/", "").strip()


def clean_author(a: dict[str, Any]) -> str:
    return (a.get("author") or {}).get("display_name") or ""


def simplify(w: dict[str, Any], query_slug: str, query_text: str, score: float) -> dict[str, Any]:
    loc = w.get("primary_location") or {}
    src = (loc.get("source") or {}) if isinstance(loc.get("source"), dict) else {}
    oa = w.get("open_access") or {}
    best = w.get("best_oa_location") or {}
    abstract = reconstruct_abstract(w.get("abstract_inverted_index"))
    authors = [clean_author(a) for a in (w.get("authorships") or []) if clean_author(a)]
    return {
        "id": w.get("id"),
        "doi": w.get("doi") or "",
        "title": (w.get("display_name") or w.get("title") or "").strip(),
        "year": w.get("publication_year"),
        "date": w.get("publication_date"),
        "type": w.get("type") or "",
        "language": w.get("language") or "",
        "authors": authors,
        "venue": src.get("display_name") or "",
        "publisher": src.get("host_organization_name") or "",
        "issn": src.get("issn") or [],
        "volume": loc.get("volume") or "",
        "issue": loc.get("issue") or "",
        "pages": loc.get("first_page") and f"{loc.get('first_page')}-{loc.get('last_page') or ''}" or "",
        "cited_by_count": w.get("cited_by_count") or 0,
        "is_oa": bool(oa.get("is_oa")),
        "oa_status": oa.get("oa_status") or "closed",
        "oa_url": oa.get("oa_url") or best.get("pdf_url") or best.get("landing_page_url") or "",
        "landing_url": loc.get("landing_page_url") or (f"https://doi.org/{norm_doi(w.get('doi'))}" if w.get("doi") else (w.get("id") or "")),
        "abstract": abstract,
        "topic": ((w.get("primary_topic") or {}).get("display_name") or ""),
        "keywords": [k.get("display_name", "") for k in (w.get("keywords") or []) if k.get("display_name")],
        "query": query_slug,
        "query_text": query_text,
        "relevance": score,
        "source": "openalex",
        "verified": "metadata_only",
    }


def official_sources() -> list[dict[str, Any]]:
    base = "https://ansyshelp.ansys.com/public/views/secured/corp/v252/en/"
    docs = [
        ("Parametric Design Language Guide", "ans_apdl/Hlp_G_APDL.html", "APDL syntax, macros, parameters, arrays, control flow"),
        ("Mechanical APDL Command Reference", "ans_cmd/Hlp_C_CmdTOC.html", "Alphabetical command reference with field definitions"),
        ("Mechanical APDL Element Reference", "ans_elem/Hlp_E_ElemTOC.html", "Element formulations, KEYOPTs, real constants, DOFs"),
        ("Mechanical APDL Theory Reference", "ans_thry/thy_toc.html", "Finite element formulation and element matrices"),
        ("Modeling and Meshing Guide", "ans_msg/Hlp_G_MSG.html", "Geometry, meshing, beam orientation, section meshing"),
        ("Structural Analysis Guide", "ans_str/Hlp_G_STR.html", "Static, modal, buckling, spectrum, transient workflows"),
        ("Basic Analysis Guide", "ans_bas/Hlp_G_BAS.html", "Solution controls, loads, general postprocessing"),
        ("Advanced Analysis Guide", "ans_adv/Hlp_G_ADV.html", "Nonlinear, contact, substructuring, restart"),
        ("Material Reference", "ans_mat/Hlp_G_MAT.html", "Material models and TB/TBDATA input"),
        ("Contact Technology Guide", "ans_ctc/Hlp_G_CTC.html", "Contact pairs, formulations, real constants"),
        ("Beam and Pipe Cross Sections", "ans_str/Hlp_G_STR5_2.html", "SECTYPE/SECDATA library and custom sections"),
        ("BEAM188 Element Reference", "ans_elem/Hlp_E_BEAM188.html", "3D 2-node Timoshenko beam; KEYOPT(3), orientation node, sections"),
        ("BEAM189 Element Reference", "ans_elem/Hlp_E_BEAM189.html", "3D 3-node quadratic beam element"),
        ("SHELL181 Element Reference", "ans_elem/Hlp_E_SHELL181.html", "4-node shell with bending and membrane behavior"),
        ("SHELL281 Element Reference", "ans_elem/Hlp_E_SHELL281.html", "8-node quadratic shell element"),
        ("SOLID185 Element Reference", "ans_elem/Hlp_E_SOLID185.html", "8-node structural solid"),
        ("SOLID186 Element Reference", "ans_elem/Hlp_E_SOLID186.html", "20-node quadratic structural solid"),
        ("LINK180 Element Reference", "ans_elem/Hlp_E_LINK180.html", "3D spar / truss element"),
        ("COMBIN14 Element Reference", "ans_elem/Hlp_E_COMBIN14.html", "Spring-damper element; KEYOPT(2)/(3) and R constants"),
        ("COMBIN39 Element Reference", "ans_elem/Hlp_E_COMBIN39.html", "Nonlinear force-deflection spring"),
        ("COMBIN40 Element Reference", "ans_elem/Hlp_E_COMBIN40.html", "Spring-slider-damper element"),
        ("MASS21 Element Reference", "ans_elem/Hlp_E_MASS21.html", "Point mass with optional rotary inertia"),
        ("MPC184 Element Reference", "ans_elem/Hlp_E_MPC184.html", "Rigid link/beam and joint constraints"),
        ("SURF154 Element Reference", "ans_elem/Hlp_E_SURF154.html", "3D surface effect element for pressure and loads"),
        ("TARGE170 Element Reference", "ans_elem/Hlp_E_TARGE170.html", "3D target surface for contact"),
        ("CONTA174 Element Reference", "ans_elem/Hlp_E_CONTA174.html", "3D 8-node surface-to-surface contact"),
        ("SECDATA Command Reference", "ans_cmd/Hlp_C_SECDATA.html", "Section geometry fields for BEAM, SHELL and other subtypes"),
        ("SECTYPE Command Reference", "ans_cmd/Hlp_C_SECTYPE.html", "Section type and subtype definition"),
        ("CERIG Command Reference", "ans_cmd/Hlp_C_CERIG.html", "Rigid region constraint equations"),
        ("CE Command Reference", "ans_cmd/Hlp_C_CE.html", "General constraint equations"),
        ("CP Command Reference", "ans_cmd/Hlp_C_CP.html", "Coupled degree-of-freedom sets"),
        ("D Command Reference", "ans_cmd/Hlp_C_D.html", "Nodal DOF constraints"),
        ("F Command Reference", "ans_cmd/Hlp_C_F.html", "Nodal force loads"),
        ("SFBEAM Command Reference", "ans_cmd/Hlp_C_SFBEAM.html", "Beam surface loads"),
        ("LESIZE Command Reference", "ans_cmd/Hlp_C_LESIZE.html", "Line division and element sizing"),
        ("LMESH Command Reference", "ans_cmd/Hlp_C_LMESH.html", "Line meshing for beams"),
        ("AMESH Command Reference", "ans_cmd/Hlp_C_AMESH.html", "Area meshing"),
        ("VMESH Command Reference", "ans_cmd/Hlp_C_VMESH.html", "Volume meshing"),
        ("/ESHAPE Command Reference", "ans_cmd/Hlp_C_ESHAPE.html", "Solid rendering of beams, shells and sections"),
        ("COMBIN14 Theory Reference", "ans_thry/thy_el14.html", "Spring-damper stiffness and damping matrices"),
        ("BEAM188 Theory Reference", "ans_thry/thy_el188.html", "Timoshenko beam shape functions and integration"),
        ("SHELL181 Theory Reference", "ans_thry/thy_el181.html", "Shell formulation and shear correction"),
        ("Automatic Element Technology Selection", "ans_elem/Hlp_E_AutoSelectElems.html", "Recommended KEYOPTs for nonlinear material models"),
        ("VM134 Verification Example", "ans_vm/Hlp_V_VM134.html", "Clamped I-beam plastic bending with BEAM188"),
        ("VMR031 Verification Example", "ans_vm/vmr031t3181txt.html", "Layered shell verification with SHELL181"),
    ]
    out: list[dict[str, Any]] = []
    for i, (title, rel, note) in enumerate(docs, 1):
        out.append({
            "id": f"ANSYS-DOC-{i:03d}",
            "doi": "",
            "title": title,
            "year": 2025,
            "date": "2025-01-01",
            "type": "official_documentation",
            "language": "en",
            "authors": ["Ansys, Inc."],
            "venue": "Ansys Mechanical APDL Help (v252)",
            "publisher": "Ansys, Inc.",
            "issn": [],
            "volume": "", "issue": "", "pages": "",
            "cited_by_count": 0,
            "is_oa": True,
            "oa_status": "official",
            "oa_url": base + rel,
            "landing_url": base + rel,
            "abstract": note,
            "topic": "ANSYS APDL reference",
            "keywords": ["ANSYS", "APDL", "official documentation"],
            "query": "official_docs",
            "query_text": "Ansys Mechanical APDL Help",
            "relevance": 10.0,
            "source": "ansys_official",
            "verified": "official_documentation",
        })
    return out


def curated_books_and_standards() -> list[dict[str, Any]]:
    items = [
        ("Finite Element Procedures", ["Klaus-Jürgen Bathe"], 2014, "book", "Prentice Hall", "https://www.pearson.com/", "General FE theory: formulation, convergence, beams, shells, dynamics, nonlinear analysis"),
        ("The Finite Element Method: Its Basis and Fundamentals", ["O. C. Zienkiewicz", "R. L. Taylor", "J. Z. Zhu"], 2013, "book", "Elsevier", "https://doi.org/10.1016/C2009-0-63230-2", "FE fundamentals, patch tests, locking, error estimation"),
        ("Concepts and Applications of Finite Element Analysis", ["Robert D. Cook", "David S. Malkus", "Michael E. Plesha", "Robert J. Witt"], 2001, "book", "Wiley", "https://www.wiley.com/", "Element behavior, modeling judgment, stress recovery"),
        ("Bridge Deck Behaviour", ["E. C. Hambly"], 1991, "book", "E & FN Spon", "https://doi.org/10.1201/9781482295128", "Grillage and slab grillage idealization of bridge decks"),
        ("Bridge Deck Analysis", ["Eugene J. O'Brien", "Damien L. Keogh"], 1999, "book", "E & FN Spon", "https://doi.org/10.1201/9781482272365", "Deck modeling, grillage, influence surfaces"),
        ("Cable Supported Bridges: Concept and Design", ["Niels J. Gimsing", "Christos T. Georgakis"], 2011, "book", "Wiley", "https://doi.org/10.1002/9781119953354", "Cable-stayed and suspension bridge structural systems"),
        ("Cable-Stayed Bridges: Theory and Design", ["M. S. Troitsky"], 1988, "book", "Blackwell Scientific", "https://www.worldcat.org/", "Cable-stayed bridge analysis and design"),
        ("Construction and Design of Cable-Stayed Bridges", ["Walter Podolny", "John B. Scalzi"], 1986, "book", "Wiley", "https://www.worldcat.org/", "Cable-stayed bridge construction and structural behavior"),
        ("Bridge Engineering: Design, Rehabilitation, and Maintenance of Modern Highway Bridges", ["Jim J. Zhao", "Demetrios E. Tonias"], 2012, "book", "McGraw-Hill", "https://www.mheducation.com/", "Highway bridge design and rating practice"),
        ("Seismic Design and Retrofit of Bridges", ["M. J. N. Priestley", "F. Seible", "G. M. Calvi"], 1996, "book", "Wiley", "https://doi.org/10.1002/9780470172857", "Seismic response, ductility, capacity design of bridges"),
        ("Dynamics of Structures: Theory and Applications to Earthquake Engineering", ["Anil K. Chopra"], 2016, "book", "Pearson", "https://www.pearson.com/", "Modal analysis, response spectrum, time history"),
        ("Structural Dynamics: Theory and Computation", ["Mario Paz", "Young Hoon Kim"], 2019, "book", "Springer", "https://doi.org/10.1007/978-3-319-94743-3", "Eigenvalue problems, damping, numerical integration"),
        ("AASHTO LRFD Bridge Design Specifications", ["American Association of State Highway and Transportation Officials"], 2020, "standard", "AASHTO", "https://store.transportation.org/", "US bridge design load combinations and limit states"),
        ("AASHTO Guide Specifications for LRFD Seismic Bridge Design", ["AASHTO"], 2011, "standard", "AASHTO", "https://store.transportation.org/", "Seismic design and modeling provisions for bridges"),
        ("Eurocode 1: Actions on structures - Part 2: Traffic loads on bridges (EN 1991-2)", ["CEN"], 2003, "standard", "CEN", "https://eurocodeapplied.com/", "European traffic load models for bridges"),
        ("Eurocode 8: Design of structures for earthquake resistance - Part 2: Bridges (EN 1998-2)", ["CEN"], 2005, "standard", "CEN", "https://eurocodeapplied.com/", "European seismic design rules for bridges"),
        ("JTG D60-2015 General Specifications for Design of Highway Bridges and Culverts", ["Ministry of Transport of the PRC"], 2015, "standard", "China Communications Press", "https://www.mot.gov.cn/", "Chinese highway bridge design loads and combinations"),
        ("JTG/T 3360-01-2018 Wind-Resistant Design Specification for Highway Bridges", ["Ministry of Transport of the PRC"], 2018, "standard", "China Communications Press", "https://www.mot.gov.cn/", "Chinese bridge wind resistance design specification"),
        ("JTG/T 2231-01-2020 Specifications for Seismic Design of Highway Bridges", ["Ministry of Transport of the PRC"], 2020, "standard", "China Communications Press", "https://www.mot.gov.cn/", "Chinese highway bridge seismic design specification"),
        ("JTG 3362-2018 Specifications for Design of Highway Reinforced Concrete and Prestressed Concrete Bridges and Culverts", ["Ministry of Transport of the PRC"], 2018, "standard", "China Communications Press", "https://www.mot.gov.cn/", "Chinese concrete and prestressed bridge design specification"),
        ("JTG D64-2015 Specifications for Design of Highway Steel Bridges", ["Ministry of Transport of the PRC"], 2015, "standard", "China Communications Press", "https://www.mot.gov.cn/", "Chinese steel bridge design specification"),
        ("GB 50011-2010 Code for Seismic Design of Buildings (2016 edition)", ["Ministry of Housing and Urban-Rural Development of the PRC"], 2016, "standard", "China Architecture & Building Press", "https://www.mohurd.gov.cn/", "Chinese seismic design framework referenced by bridge projects"),
        ("FHWA-HIF-12-026 LRFD Seismic Analysis and Design of Transportation Geotechnical Features and Structural Foundations", ["FHWA"], 2011, "manual", "Federal Highway Administration", "https://www.fhwa.dot.gov/", "Geotechnical seismic analysis and foundation modeling reference"),
        ("ANSYS Mechanical APDL Verification Manual", ["Ansys, Inc."], 2025, "official_documentation", "Ansys, Inc.", "https://ansyshelp.ansys.com/", "Benchmark verification problems for elements, materials and solvers"),
    ]
    out = []
    for i, (title, authors, year, typ, pub, url, note) in enumerate(items, 1):
        out.append({
            "id": f"BOOK-STD-{i:03d}", "doi": norm_doi(url) if "doi.org" in url else "",
            "title": title, "year": year, "date": f"{year}-01-01", "type": typ, "language": "en",
            "authors": authors, "venue": pub, "publisher": pub, "issn": [], "volume": "", "issue": "", "pages": "",
            "cited_by_count": 0, "is_oa": False, "oa_status": "curated", "oa_url": "", "landing_url": url,
            "abstract": note, "topic": "Bridge / FE reference book or standard", "keywords": ["book", "standard", "reference"],
            "query": "curated_books_standards", "query_text": "Curated authoritative books and design standards",
            "relevance": 10.0, "source": "curated", "verified": "curated_bibliographic_record",
        })
    return out


def to_bibtex(rec: dict[str, Any]) -> str:
    key = re.sub(r"[^A-Za-z0-9]+", "", (rec.get("authors") or ["anon"])[0].split()[-1] if rec.get("authors") else "anon")
    key += str(rec.get("year") or "nd") + re.sub(r"[^A-Za-z0-9]+", "", rec.get("title", "")[:24])
    typ = "article" if rec.get("type") == "article" else "misc"
    fields = [
        ("title", rec.get("title", "")),
        ("author", " and ".join(rec.get("authors") or [])),
        ("year", str(rec.get("year") or "")),
        ("journal", rec.get("venue", "")),
        ("doi", rec.get("doi", "")),
        ("url", rec.get("landing_url", "")),
        ("note", f"Source: {rec.get('source')}; verified: {rec.get('verified')}"),
    ]
    body = ",\n".join(f"  {k} = {{{v}}}" for k, v in fields if v)
    return f"@{typ}{{{key},\n{body}\n}}\n"


def to_ris(rec: dict[str, Any]) -> str:
    lines = [f"TY  - {'JOUR' if rec.get('type') == 'article' else 'GEN'}"]
    lines += [f"TI  - {rec.get('title', '')}"]
    lines += [f"AU  - {a}" for a in rec.get("authors") or []]
    if rec.get("year"):
        lines.append(f"PY  - {rec['year']}")
    if rec.get("venue"):
        lines.append(f"JO  - {rec['venue']}")
    if rec.get("doi"):
        lines.append(f"DO  - {rec['doi']}")
    if rec.get("landing_url"):
        lines.append(f"UR  - {rec['landing_url']}")
    lines.append("ER  - ")
    return "\n".join(lines) + "\n"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    records: dict[str, dict[str, Any]] = {}
    stats: dict[str, int] = {}

    for slug, query in QUERIES:
        rows = fetch_query(slug, query)
        stats[slug] = len(rows)
        added = 0
        for w in rows:
            if w.get("is_retracted"):
                continue
            title = (w.get("display_name") or w.get("title") or "").strip()
            if not title:
                continue
            abstract = reconstruct_abstract(w.get("abstract_inverted_index"))
            ok, score = relevance(title, abstract)
            if not ok:
                continue
            rec = simplify(w, slug, query, score)
            doi = norm_doi(rec["doi"])
            key = f"doi:{doi}" if doi else f"oa:{rec['id']}"
            if key in records:
                # keep record with richer abstract / higher relevance
                if rec["relevance"] > records[key]["relevance"]:
                    records[key]["relevance"] = rec["relevance"]
                continue
            records[key] = rec
            added += 1
        print(f"{slug:20s} fetched={len(rows):3d} added={added:3d} total={len(records):4d}")

    for rec in official_sources() + curated_books_and_standards():
        key = rec["id"]
        records[key] = rec

    rows = sorted(records.values(), key=lambda r: (-(r.get("relevance") or 0), -(r.get("cited_by_count") or 0), -(r.get("year") or 0)))
    for i, rec in enumerate(rows, 1):
        rec["uid"] = f"SRC-{i:04d}"
        # Compact abstract stored for search; full record kept in JSONL.
        rec["abstract"] = re.sub(r"\s+", " ", rec.get("abstract") or "").strip()

    # JSONL
    with (OUT / "sources.jsonl").open("w", encoding="utf-8") as f:
        for rec in rows:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    # CSV
    cols = ["uid", "title", "authors", "year", "venue", "publisher", "type", "language", "doi", "landing_url", "oa_url", "is_oa", "oa_status", "cited_by_count", "topic", "query", "source", "verified", "relevance", "abstract"]
    with (OUT / "sources.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        writer.writeheader()
        for rec in rows:
            row = dict(rec)
            row["authors"] = "; ".join(rec.get("authors") or [])
            writer.writerow(row)

    # BibTeX and RIS
    (OUT / "sources.bib").write_text("\n".join(to_bibtex(r) for r in rows), encoding="utf-8")
    (OUT / "sources.ris").write_text("\n".join(to_ris(r) for r in rows), encoding="utf-8")

    # Compact JSON for the Atlas (exclude long abstracts except first 320 chars)
    atlas_rows = []
    for r in rows:
        item = {k: r.get(k) for k in ["uid", "id", "title", "year", "type", "language", "authors", "venue", "doi", "landing_url", "oa_url", "is_oa", "oa_status", "cited_by_count", "topic", "source", "verified", "relevance"]}
        item["abstract"] = (r.get("abstract") or "")[:360]
        atlas_rows.append(item)
    (ROOT / "atlas" / "data" / "sources.json").write_text(json.dumps(atlas_rows, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # Stats
    by_year: dict[str, int] = {}
    by_source: dict[str, int] = {}
    by_decade: dict[str, int] = {}
    oa_count = 0
    with_doi = 0
    for r in rows:
        y = r.get("year") or 0
        by_year[str(y)] = by_year.get(str(y), 0) + 1
        by_decade[f"{(y // 10) * 10}s"] = by_decade.get(f"{(y // 10) * 10}s", 0) + 1
        by_source[r.get("source", "")] = by_source.get(r.get("source", ""), 0) + 1
        oa_count += 1 if r.get("is_oa") else 0
        with_doi += 1 if r.get("doi") else 0
    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_records": len(rows),
        "peer_reviewed_or_preprint": sum(1 for r in rows if r.get("source") == "openalex"),
        "official_documentation": by_source.get("ansys_official", 0),
        "curated_books_standards": by_source.get("curated", 0),
        "with_doi": with_doi,
        "open_access_records": oa_count,
        "queries": len(QUERIES),
        "query_fetched": stats,
        "by_source": by_source,
        "by_decade": dict(sorted(by_decade.items())),
        "by_year": dict(sorted(by_year.items())),
        "note": "OpenAlex records are metadata-verified, not full-text read. Official documentation and curated books/standards are linked for the user to consult.",
    }
    (OUT / "source_stats.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ["total_records", "peer_reviewed_or_preprint", "official_documentation", "curated_books_standards", "with_doi", "open_access_records"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
