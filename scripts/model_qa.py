#!/usr/bin/env python3
"""Deterministic quality gate for a BridgeSpec JSON file.

The QA gate runs before any APDL is generated. It checks unit coherence,
geometry closure, section sanity, bearing consistency and material ranges, and
computes the derived quantities that later steps (generator, report) rely on.

Usage:
    python scripts/model_qa.py assets/schemas/bridge_spec.example.json --pretty
    python scripts/model_qa.py spec.json --json report.json

Exit code 0 when no error-severity finding, 1 otherwise.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Coherent unit sets accepted by the gate. Mixing sets is a common cause of
# models that are off by 10^3 or 10^6.
UNIT_SETS = {
    ("m", "N", "kg", "Pa", "m/s2"): {"label": "SI (m, N, kg, Pa, m/s2)"},
    ("mm", "N", "t", "MPa", "mm/s2"): {"label": "mm-N-t-MPa (common in Chinese bridge practice)"},
    ("m", "kN", "t", "kPa", "m/s2"): {"label": "m-kN-t-kPa"},
}

# Families handled by scripts/generate_bridge_model.py. Other families are
# valid specs but need manual adaptation of a verified template.
GENERATED_FAMILIES = {"grillage"}


@dataclass
class Finding:
    severity: str  # error | warning | info
    code: str
    path: str
    message: str


@dataclass
class Report:
    spec: str
    findings: list[Finding] = field(default_factory=list)
    derived: dict = field(default_factory=dict)

    def add(self, severity: str, code: str, path: str, message: str) -> None:
        self.findings.append(Finding(severity, code, path, message))

    @property
    def errors(self) -> int:
        return sum(1 for f in self.findings if f.severity == "error")

    @property
    def warnings(self) -> int:
        return sum(1 for f in self.findings if f.severity == "warning")

    def to_dict(self) -> dict:
        return {
            "spec": self.spec,
            "ok": self.errors == 0,
            "errors": self.errors,
            "warnings": self.warnings,
            "derived": self.derived,
            "findings": [asdict(f) for f in self.findings],
        }


def num(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def positive(spec: dict, path: str, rep: Report, required: bool = True) -> float | None:
    cur = spec
    for key in path.split("."):
        if not isinstance(cur, dict) or key not in cur:
            if required:
                rep.add("error", "Q001", path, "Required field is missing.")
            return None
        cur = cur[key]
    if cur is None:
        if required:
            rep.add("error", "Q001", path, "Required value is null.")
        return None
    if not num(cur):
        rep.add("error", "Q002", path, f"Expected a number, got {type(cur).__name__}.")
        return None
    if cur <= 0:
        rep.add("error", "Q003", path, f"Must be > 0, got {cur}.")
        return None
    return float(cur)


def check_units(spec: dict, rep: Report) -> None:
    u = spec.get("units")
    if not isinstance(u, dict):
        rep.add("error", "Q010", "units", "Missing units block.")
        return
    keys = ("length", "force", "mass", "stress", "acceleration")
    missing = [k for k in keys if not u.get(k)]
    if missing:
        rep.add("error", "Q011", "units", f"Missing unit declarations: {', '.join(missing)}.")
        return
    key = tuple(str(u[k]).strip() for k in keys)
    if key not in UNIT_SETS:
        rep.add("error", "Q012", "units",
                f"Unit set {key} is not a recognised coherent set. Use one of: " +
                "; ".join(v["label"] for v in UNIT_SETS.values()) + ".")
    else:
        rep.derived["unit_set"] = UNIT_SETS[key]["label"]
    if key[0] != "m" or key[3] != "Pa":
        rep.add("info", "Q013", "units",
                "Non-SI units selected. The generator and templates assume m, N, Pa, kg, s; convert before generating.")


def check_geometry(spec: dict, rep: Report) -> None:
    typ = spec.get("typology", {})
    spans = typ.get("spans_m")
    if not isinstance(spans, list) or not spans:
        rep.add("error", "Q020", "typology.spans_m", "spans_m must be a non-empty list of span lengths.")
        return
    if not all(num(s) and s > 0 for s in spans):
        rep.add("error", "Q021", "typology.spans_m", "Every span must be a positive number.")
        return
    total = float(typ.get("total_length_m", 0) or 0)
    span_sum = float(sum(spans))
    rep.derived["span_sum_m"] = round(span_sum, 4)
    if total > 0 and abs(total - span_sum) > 1e-3 * max(1.0, span_sum):
        rep.add("error", "Q022", "typology.total_length_m",
                f"total_length_m ({total}) does not equal the sum of spans ({span_sum}).")
    if len(spans) > 1:
        rep.add("info", "Q023", "typology.spans_m",
                f"{len(spans)} spans detected. The built-in grillage generator only covers single-span models; continuous layouts need the multi-span branch or manual adaptation.")
    width = positive(spec, "typology.deck_width_m", rep)
    if width is None:
        return
    if width < 3.0:
        rep.add("warning", "Q024", "typology.deck_width_m", f"Deck width {width} m is unusually narrow for a road bridge; confirm units.")
    skew = typ.get("skew_deg", 0.0) or 0.0
    if not num(skew) or abs(skew) > 45:
        rep.add("error", "Q025", "typology.skew_deg", "skew_deg must be between -45 and 45 (or 0 for a right bridge).")
    elif abs(skew) > 0.01:
        rep.add("warning", "Q026", "typology.skew_deg",
                "Skew is non-zero. Orthogonal grillage templates do not model skew directly; use a skewed node grid or a shell model.")
    radius = typ.get("curvature_radius_m")
    if radius is not None:
        rep.add("warning", "Q027", "typology.curvature_radius_m",
                "Curved alignment declared. Straight templates do not apply; build a curved grillage/shell grid.")


def check_girders(spec: dict, rep: Report) -> None:
    g = spec.get("girders", {})
    if not isinstance(g, dict):
        rep.add("error", "Q030", "girders", "Missing girders block.")
        return
    ng = positive(spec, "girders.count", rep)
    if ng is not None and (ng < 2 or ng != int(ng)):
        rep.add("error", "Q031", "girders.count", f"Girder count must be an integer >= 2, got {ng}.")
    spacing = positive(spec, "girders.spacing_m", rep)
    width = spec.get("typology", {}).get("deck_width_m")
    overhang = g.get("edge_overhang_m")
    if spacing is not None and ng is not None and num(width):
        expected_overhang = (float(width) - (ng - 1) * spacing) / 2.0
        rep.derived["edge_overhang_from_width_m"] = round(expected_overhang, 4)
        if expected_overhang < -1e-6:
            rep.add("error", "Q032", "girders.spacing_m",
                    f"{int(ng)} girders at {spacing} m spacing need {(ng - 1) * spacing:.2f} m, which exceeds the {width} m deck width.")
        elif num(overhang) and abs(float(overhang) - expected_overhang) > 0.02:
            rep.add("warning", "Q033", "girders.edge_overhang_m",
                    f"Declared overhang {overhang} m disagrees with (deck_width - (count-1)*spacing)/2 = {expected_overhang:.3f} m.")
        if expected_overhang > 0.5 * spacing:
            rep.add("warning", "Q034", "typology.deck_width_m",
                    f"Edge overhang {expected_overhang:.2f} m exceeds half the girder spacing ({0.5 * spacing:.2f} m); check the edge girder position.")

    depth = positive(spec, "girders.depth_m", rep)
    web = positive(spec, "girders.web_thickness_m", rep)
    b_bot = positive(spec, "girders.bottom_flange_width_m", rep)
    t_bot = positive(spec, "girders.bottom_flange_thickness_m", rep)
    b_top = positive(spec, "girders.top_flange_width_m", rep)
    t_top = positive(spec, "girders.top_flange_thickness_m", rep)
    spans = spec.get("typology", {}).get("spans_m") or []
    if depth is not None and spans and num(spans[0]):
        span = float(spans[0])
        ratio = span / depth
        rep.derived["span_depth_ratio"] = round(ratio, 2)
        if ratio > 28:
            rep.add("warning", "Q035", "girders.depth_m",
                    f"Span/depth = {ratio:.1f} is very slender for a concrete girder bridge (typical 12-20). Verify depth and units.")
        if ratio < 6:
            rep.add("warning", "Q036", "girders.depth_m", f"Span/depth = {ratio:.1f} is unusually stocky; verify the units of span and depth.")
    if depth is not None and t_bot is not None and t_top is not None and web is not None:
        if t_bot + t_top >= depth:
            rep.add("error", "Q037", "girders", f"Flange thicknesses ({t_bot} + {t_top}) leave no web depth within total depth {depth} m.")
        elif web > 0.9 * depth:
            rep.add("warning", "Q038", "girders.web_thickness_m", "Web thickness is close to the full depth; check the section orientation (B vs H).")
    if spacing is not None and b_top is not None and b_top > spacing * 1.05:
        rep.add("warning", "Q039", "girders.top_flange_width_m",
                f"Top flange (effective slab) width {b_top} m exceeds the girder spacing {spacing} m; tributary area overlaps the neighbour.")
    if b_bot is not None and b_top is not None and b_bot > b_top:
        rep.add("info", "Q040", "girders.bottom_flange_width_m",
                "Bottom flange is wider than the top flange; confirm this is intended (inverted T or box).")
    if ng is not None and ng == 1:
        rep.add("info", "Q041", "girders.count", "Single girder: a spine model cannot represent load distribution or torsion.")

    # Derived section properties for the equivalent I-section used by template 01.
    if all(v is not None for v in (depth, web, b_bot, t_bot, b_top, t_top)):
        hw = depth - t_bot - t_top
        area = b_bot * t_bot + b_top * t_top + web * hw
        y_bot = t_bot / 2.0
        y_top = depth - t_top / 2.0
        y_web = t_bot + hw / 2.0
        y_bar = (b_bot * t_bot * y_bot + b_top * t_top * y_top + web * hw * y_web) / area
        iyy = (b_bot * t_bot ** 3 / 12 + b_bot * t_bot * (y_bar - y_bot) ** 2
               + b_top * t_top ** 3 / 12 + b_top * t_top * (y_bar - y_top) ** 2
               + web * hw ** 3 / 12 + web * hw * (y_bar - y_web) ** 2)
        izz = t_bot * b_bot ** 3 / 12 + t_top * b_top ** 3 / 12 + hw * web ** 3 / 12
        rep.derived["section"] = {
            "area_m2": round(area, 5),
            "centroid_from_bottom_m": round(y_bar, 4),
            "Iyy_m4": round(iyy, 5),
            "Izz_m4": round(izz, 5),
            "web_depth_m": round(hw, 4),
        }
        declared_a = g.get("section_area_m2")
        if num(declared_a) and abs(float(declared_a) - area) > 0.02 * area:
            rep.add("warning", "Q042", "girders.section_area_m2",
                    f"Declared area {declared_a} m2 differs from the geometry-derived {area:.4f} m2 by more than 2%.")
        declared_i = g.get("second_moment_m4")
        if num(declared_i) and abs(float(declared_i) - iyy) > 0.05 * iyy:
            rep.add("warning", "Q043", "girders.second_moment_m4",
                    f"Declared I {declared_i} m4 differs from the geometry-derived Iyy {iyy:.4f} m4 by more than 5%.")


def check_diaphragms(spec: dict, rep: Report) -> None:
    d = spec.get("diaphragms")
    if d is None:
        rep.add("warning", "Q050", "diaphragms", "No diaphragms declared. Without transverse diaphragms a grillage model has no load transfer between girders.")
        return
    count = d.get("count_per_span")
    if not num(count) or count < 2:
        rep.add("warning", "Q051", "diaphragms.count_per_span",
                "Fewer than 2 diaphragms per span: end diaphragms are normally present at both supports.")
    depth = positive(spec, "diaphragms.depth_m", rep, required=False)
    gdepth = spec.get("girders", {}).get("depth_m")
    if depth is not None and num(gdepth) and depth > gdepth:
        rep.add("error", "Q052", "diaphragms.depth_m", f"Diaphragm depth {depth} m exceeds girder depth {gdepth} m.")
    positive(spec, "diaphragms.thickness_m", rep, required=False)


def check_materials(spec: dict, rep: Report) -> None:
    mats = spec.get("materials")
    if not isinstance(mats, list) or not mats:
        rep.add("error", "Q060", "materials", "At least one material must be declared.")
        return
    for i, m in enumerate(mats):
        base = f"materials[{i}]"
        e = m.get("E_Pa")
        if not num(e) or e <= 0:
            rep.add("error", "Q061", f"{base}.E_Pa", "E_Pa must be a positive number in Pa.")
        elif not (1e9 <= e <= 3e11):
            rep.add("warning", "Q062", f"{base}.E_Pa",
                    f"E = {e:.3e} Pa is outside the usual range for bridge materials (2e9-2.1e11 Pa). Concrete is 2.5e10-3.6e10, steel ~2.06e11.")
        nu = m.get("nu")
        if not num(nu) or not (0.0 <= nu < 0.5):
            rep.add("error", "Q063", f"{base}.nu", f"Poisson ratio must be in [0, 0.5), got {nu}.")
        rho = m.get("density_kg_m3")
        if not num(rho) or rho <= 0:
            rep.add("error", "Q064", f"{base}.density_kg_m3", "density_kg_m3 must be positive (used for self-weight).")
        elif not (500 <= rho <= 8000):
            rep.add("warning", "Q065", f"{base}.density_kg_m3",
                    f"Density {rho} kg/m3 is outside the usual range (concrete 2400-2600, steel 7850).")
        if not m.get("source"):
            rep.add("warning", "Q066", f"{base}.source", "No source recorded for this material. Cite the code table or test report.")


def check_supports(spec: dict, rep: Report) -> None:
    s = spec.get("supports")
    if not isinstance(s, dict):
        rep.add("error", "Q070", "supports", "Missing supports block.")
        return
    scheme = s.get("scheme")
    if scheme not in {"simple", "continuous", "fixed", "spring"}:
        rep.add("error", "Q071", "supports.scheme", f"Unsupported support scheme '{scheme}'. Use simple, continuous, fixed or spring.")
    ng = spec.get("girders", {}).get("count")
    n_spans = len(spec.get("typology", {}).get("spans_m") or [])
    n_lines = n_spans + 1 if n_spans else 2
    n_b = s.get("bearings_per_support_line")
    if not num(n_b) or n_b < 1:
        rep.add("error", "Q072", "supports.bearings_per_support_line", "Must be a positive integer.")
    elif num(ng) and int(n_b) != int(ng):
        rep.add("warning", "Q073", "supports.bearings_per_support_line",
                f"{int(n_b)} bearings per line for {int(ng)} girders. A bearing under every girder is the usual arrangement; confirm.")
    restraints = s.get("restraints")
    if not isinstance(restraints, list) or not restraints:
        rep.add("error", "Q074", "supports.restraints", "List the restrained DOF (e.g. [\"UY\", \"UZ\"]).")
    else:
        if "UY" not in [r.upper() for r in restraints]:
            rep.add("error", "Q075", "supports.restraints", "Vertical restraint UY is missing; the bridge would fall under gravity.")
        if not any(r.upper() == "UX" for r in restraints) and not num(s.get("longitudinal_fixed_count")):
            rep.add("error", "Q076", "supports.restraints",
                    "No UX restraint and no longitudinal_fixed_count: the deck is free to drift longitudinally.")
    fixed = s.get("longitudinal_fixed_count")
    if scheme == "simple":
        if not num(fixed) or int(fixed) < 1:
            rep.add("error", "Q077", "supports.longitudinal_fixed_count",
                    "A simply supported bridge needs at least one longitudinally fixed bearing to remove rigid-body motion in X.")
        elif num(n_lines):
            rep.add("info", "Q078", "supports.longitudinal_fixed_count",
                    f"{int(fixed)} fixed bearing(s) over {n_lines} support lines; all remaining bearings must be free in X (sliding).")
    if scheme == "spring":
        k = s.get("vertical_stiffness_N_m")
        if not num(k) or k <= 0:
            rep.add("error", "Q079", "supports.vertical_stiffness_N_m", "A spring scheme needs a positive vertical stiffness per bearing in N/m.")
        else:
            # typical elastomeric pad: K = E*A/t, order 1e8-1e9 N/m
            if not (1e6 <= k <= 1e10):
                rep.add("warning", "Q080", "supports.vertical_stiffness_N_m",
                        f"Vertical bearing stiffness {k:.3e} N/m is outside the typical elastomeric range (1e7-2e9 N/m).")
    if scheme == "fixed":
        rep.add("info", "Q081", "supports.scheme",
                "Fully fixed supports generate large moments and restraint forces; use only when the pier/deck connection really is monolithic.")
    if scheme == "simple" and s.get("bearing_type") == "elastomeric" and not num(s.get("vertical_stiffness_N_m")):
        rep.add("info", "Q082", "supports.bearing_type",
                "Elastomeric bearings modelled as rigid restraints. If bearing deformation matters, switch to the spring scheme (template 07).")


def check_loads_analysis(spec: dict, rep: Report) -> None:
    loads = spec.get("loads", {})
    if loads.get("self_weight"):
        g = loads.get("gravity_m_s2", 9.81)
        if not num(g) or not (9.0 <= g <= 10.5):
            rep.add("warning", "Q090", "loads.gravity_m_s2", f"Gravity {g} m/s2 looks wrong; standard gravity is 9.81 m/s2.")
    else:
        rep.add("warning", "Q091", "loads.self_weight", "Self-weight is disabled. A bridge model without self-weight is rarely useful as a baseline.")
    analysis = spec.get("analysis", {})
    if not analysis.get("static"):
        rep.add("error", "Q092", "analysis.static", "A static solution is required as the baseline load case.")
    modal = analysis.get("modal")
    if modal is not None:
        modes = modal.get("modes") if isinstance(modal, dict) else None
        if not num(modes) or modes < 1:
            rep.add("error", "Q093", "analysis.modal.modes", "Modal analysis needs a positive number of modes.")
        elif modes > 200:
            rep.add("warning", "Q094", "analysis.modal.modes", "More than 200 modes requested; check cost and convergence.")
    if analysis.get("buckling") is not None:
        b = analysis["buckling"]
        n = b.get("modes") if isinstance(b, dict) else None
        if not num(n) or n < 1:
            rep.add("warning", "Q095", "analysis.buckling.modes", "Buckling requested without a mode count; set at least 1.")
    if analysis.get("moving_load") is not None:
        mv = analysis["moving_load"]
        steps = mv.get("steps") if isinstance(mv, dict) else None
        if not num(steps) or steps < 2:
            rep.add("warning", "Q096", "analysis.moving_load.steps", "Moving load needs at least 2 load positions.")

    mesh = spec.get("mesh", {})
    ne = mesh.get("elements_per_span")
    if num(ne):
        if int(ne) < 8:
            rep.add("warning", "Q097", "mesh.elements_per_span",
                    f"{int(ne)} elements per span is coarse for global behaviour; 8-12 elements per span with cubic BEAM188 is the verified starting point.")
        if int(ne) % 2 == 1:
            rep.add("warning", "Q098", "mesh.elements_per_span",
                    "Odd element count per span puts no node at midspan; use an even count.")
        if int(ne) != ne:
            rep.add("error", "Q099", "mesh.elements_per_span", "Element count must be an integer.")


def compute_weight(spec: dict, rep: Report) -> None:
    sec = rep.derived.get("section")
    mats = spec.get("materials") or []
    loads = spec.get("loads") or {}
    if not sec or not mats:
        return
    rho = mats[0].get("density_kg_m3")
    g = loads.get("gravity_m_s2", 9.81)
    ng = spec.get("girders", {}).get("count")
    spans = spec.get("typology", {}).get("spans_m") or []
    if not (num(rho) and num(g) and num(ng) and spans):
        return
    total_len = float(sum(spans))
    w_girder = sec["area_m2"] * float(rho) * float(g)  # N/m per girder
    rep.derived["self_weight"] = {
        "per_girder_N_m": round(w_girder, 1),
        "total_girders_N": round(w_girder * float(ng) * total_len, 1),
        "support_line_reaction_N": round(w_girder * float(ng) * total_len / 2.0, 1),
        "note": "Girder self-weight only; diaphragms, slab outside the top flange, pavement and barriers are additional.",
    }


def run_qa(spec: dict, name: str = "<spec>") -> Report:
    rep = Report(spec=name)
    if spec.get("schema") != "bridge_spec/1.0":
        rep.add("warning", "Q000", "schema", f"Expected schema 'bridge_spec/1.0', got {spec.get('schema')!r}.")
    check_units(spec, rep)
    check_geometry(spec, rep)
    check_girders(spec, rep)
    check_diaphragms(spec, rep)
    check_materials(spec, rep)
    check_supports(spec, rep)
    check_loads_analysis(spec, rep)
    compute_weight(spec, rep)

    family = spec.get("typology", {}).get("family")
    if family not in GENERATED_FAMILIES:
        rep.add("info", "Q100", "typology.family",
                f"Family '{family}' has no built-in generator; use the closest verified template and record deviations.")
    if not spec.get("open_items"):
        rep.add("warning", "Q101", "open_items", "No open items recorded. Every real drawing has unknowns; list them.")
    return rep


def print_report(rep: Report) -> None:
    status = "PASS" if rep.errors == 0 else "FAIL"
    print(f"[{status}] {rep.spec}: {rep.errors} errors, {rep.warnings} warnings")
    for f in rep.findings:
        print(f"  {f.severity.upper():7s} {f.code} {f.path}: {f.message}")
    if rep.derived:
        print("  derived:")
        for k, v in rep.derived.items():
            print(f"    {k}: {v}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Deterministic QA gate for BridgeSpec JSON files.")
    ap.add_argument("spec", help="BridgeSpec JSON file")
    ap.add_argument("--pretty", action="store_true", help="pretty-print the JSON report after the text report")
    ap.add_argument("--json", metavar="PATH", help="write the JSON report to PATH")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)

    path = Path(args.spec)
    try:
        spec = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        print(f"cannot read {path}: {exc}", file=sys.stderr)
        return 2
    rep = run_qa(spec, str(path))
    if not args.quiet:
        print_report(rep)
    if args.pretty:
        print(json.dumps(rep.to_dict(), indent=2, ensure_ascii=False))
    if args.json:
        out = Path(args.json)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(rep.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")
    return 0 if rep.errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
