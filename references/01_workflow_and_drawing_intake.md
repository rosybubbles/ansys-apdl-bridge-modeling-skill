# 01. Workflow and drawing intake

## 1. Why a drawing-to-model gate is necessary

A large language model can produce an APDL command stream that looks professional and is still wrong in four predictable ways:

1. **Geometry drift**: span, width, girder spacing, depth, skew, or haunch values are silently changed or averaged.
2. **Idealisation drift**: a shell-and-solid drawing is modelled as a single spine, but the report still claims local stresses.
3. **Boundary drift**: bearings become fixed joints, fixed bearings become rollers, or every girder is restrained longitudinally.
4. **Evidence drift**: the commands are plausible but were never executed in ANSYS, and the reported "results" are invented.

The workflow below makes each of these visible. It is deliberately stricter than a typical "generate APDL" prompt.

## 2. Coordinate and unit conventions

Use one declared global system for every new model:

- **X**: longitudinal bridge axis, positive from left abutment to right abutment.
- **Y**: vertical, positive upward.
- **Z**: transverse, positive to the right when looking along +X.
- **Units**: SI (`m`, `N`, `Pa`, `kg`, `s`) unless the source uses another coherent set.
- **Gravity**: with Y up, use `ACEL,0,+9.81,0`. ANSYS applies a body force of `-rho * a`, so a positive Y acceleration loads the structure downward. This sign was verified in ANSYS 18.0.

If the drawing is in millimetres and MPa, either convert to SI at intake or declare the coherent mm-N-MPa-t-s set. Never mix `m` geometry with `mm` section data or `MPa` with `Pa` in the same `MP` table.

## 3. Drawing intake table

For every drawing sheet, fill a table before touching APDL. A useful format:

| Item | Value | Unit | Source (sheet/detail) | Status |
|---|---:|---|---|---|
| Bridge family | prestressed concrete T-girder | - | general arrangement | given |
| Span layout | 35.0 | m | GA, span dimension | given |
| Deck width | 12.0 | m | section A-A | given |
| Girder count | 5 | - | section A-A | given |
| Girder spacing | 2.4 | m | section A-A | given |
| Edge overhang | 1.2 | m | section A-A | given |
| Girder depth | 1.6 | m | section A-A | given |
| Top flange / slab | 0.18 | m | section A-A | given |
| Bottom flange | 0.60 x 0.22 | m | section A-A | given |
| Web thickness | 0.22 | m | section A-A | given |
| Diaphragm positions | ends + midspan | - | framing plan | given |
| Concrete grade | C50 | - | general notes | given |
| Prestress | 12 strands, 139 mm2 each | - | tendon schedule | given |
| Bearing type | elastomeric, fixed + sliding | - | bearing layout | given |
| Design loads | dead + traffic + thermal | - | design criteria | given |
| Analysis target | girder forces + first 10 modes | - | brief | given |

Rules:

- **One source per number.** If a dimension is scaled from a raster image, mark it `scaled` and state the scale and pixel measurement.
- **Do not average conflicting values.** If the general arrangement says 35.0 m and the girder schedule says 34.96 m, report the conflict and ask which governs.
- **Record elevations, not only depths.** Deck top, girder soffit, bearing top, pier cap, and foundation levels determine the bearing and column lengths.
- **Record skew and curvature.** A 30-degree skew is not a straight orthogonal bridge; a curved bridge needs a radial/tangential coordinate system or local orientation nodes.
- **Record the bearing layout.** Number of bearings per pier, fixed vs sliding, transverse restraint, and whether bearings are under webs or under a single spine.
- **Record prestress and staged construction.** A prestressed girder model without tendons or equivalent loads is a different structure.

## 4. BridgeSpec

The machine-readable intake is a JSON object. Use `assets/schemas/bridge_spec.example.json` as the starting point. A minimal structure:

```json
{
  "schema_version": "1.0",
  "project": "Example 35 m five-girder bridge",
  "units": {"length": "m", "force": "N", "stress": "Pa", "mass": "kg", "acceleration": "m/s2"},
  "typology": "grillage",
  "template": "01_simply_supported_grillage",
  "geometry": {
    "spans_m": [35.0],
    "deck_width_m": 12.0,
    "girder_count": 5,
    "girder_spacing_m": 2.4,
    "girder_depth_m": 1.6,
    "top_flange_width_m": 2.4,
    "top_flange_thickness_m": 0.18,
    "bottom_flange_width_m": 0.60,
    "bottom_flange_thickness_m": 0.22,
    "web_thickness_m": 0.22,
    "diaphragm_positions_m": [0.0, 17.5, 35.0],
    "diaphragm_depth_m": 1.2,
    "diaphragm_thickness_m": 0.25
  },
  "materials": {
    "concrete": {"E_Pa": 3.45e10, "nu": 0.2, "density_kg_m3": 2500},
    "steel": {"E_Pa": 2.1e11, "nu": 0.3, "density_kg_m3": 7850}
  },
  "supports": {
    "longitudinal_fixed_bearing": "girder_1_left",
    "vertical_restrained": "all_bearings",
    "transverse_restrained": "all_bearings"
  },
  "loads": {"self_weight": true, "additional_dead_load_N_m": 0.0},
  "analysis": {"static": true, "modal": {"nmodes": 10}}
}
```

The example intentionally models a 5-girder, 35 m bridge, not the 4-girder 30 m template, to show how parameters are changed without rewriting commands.

## 5. Model basis

Write a one-page model basis before building. It should answer:

1. **Question**: what decision or quantity is the model for?
2. **System**: bridge family, spans, supports, materials, construction state.
3. **Idealisation**: element types, mesh density, section representation, connection representation.
4. **Excluded physics**: local stress, fatigue, buckling, wind, torsion, soil, creep, shrinkage, staged construction, etc.
5. **Assumptions**: every missing or simplified item and its expected effect.
6. **Verification plan**: equilibrium, analytic benchmark, mesh sensitivity, modal participation, independent check.
7. **Acceptance criteria**: e.g. reaction error < 0.5%, first vertical frequency within 5% of a beam/string estimate, deflection within 5% of a grillage/beam check.

## 6. Idealisation selection guide

### 6.1 Spine model

A single line of `BEAM188` elements along the bridge centreline, with lumped mass and section properties.

- **Use for**: preliminary global behaviour, influence lines, conceptual cable-stayed or arch studies, single-box bending.
- **Do not use for**: torsion of open sections, shear lag, distortional stress, local wheel load, anchorage design, composite slip.
- **Trap**: a single spine on one bearing line has no torsional restraint. Add `ROTX` restraints, or use two girders/shells for modal, lateral, or torsional work.

### 6.2 Grillage

Longitudinal girders and transverse diaphragms as beam elements in one plane, with an effective slab flange or separate deck stiffness/mass.

- **Use for**: simply supported and continuous girder bridges, load distribution between girders, influence lines, preliminary design.
- **Do not use for**: slab transverse bending between girders, local flange stress, wheel load patch.
- **Trap**: an "effective flange width" is not the full deck width unless the grillage is calibrated. Record how the flange width was chosen. For a composite steel bridge, do not double-count slab stiffness in both the beam flange and a separate shell.

### 6.3 Shell model

`SHELL181`/`SHELL281` top slab, cantilevers, webs, bottom slab, diaphragms.

- **Use for**: box-girder distortion, cantilever slab, shear lag, diaphragm forces, local bearing zones, composite deck with shell and beams.
- **Do not use for**: through-thickness cracking, anchor pull-out, solid bearing stress without a solid submodel.
- **Trap**: shell normals must be consistent; pressure direction and top/bottom stress depend on the normal. Offset the shell to the mid-surface, not the top surface, unless `SECOFFSET` is set deliberately.

### 6.4 Beam + link model

`BEAM188` deck/tower/arch and `LINK180` cables, hangers, or truss members.

- **Use for**: cable-stayed, suspension, arch, truss, and tower global behaviour.
- **Do not use for**: cable anchorage stress, local buckling, cable bending, wind flutter without a validated aerodynamic model.
- **Trap**: cables are straight two-node links. They have no transverse stiffness in a linear modal solve unless stress stiffening is active. Suspension bridges need `NLGEOM,ON` for static sag and a prestressed modal procedure.

### 6.5 Solid/submodel

`SOLID185`/`SOLID186`/`SOLID187` for bearings, anchorages, local buckling, wheel contact, pile caps.

- **Use for**: local stress concentrations, contact, anchorage, bearing plate, fatigue hot spots.
- **Do not use for**: whole-bridge global analysis; mesh size and DOF count become unmanageable.
- **Trap**: submodel boundary displacements must come from a converged global model and be interpolated at the cut boundary. Do not clamp the cut.

## 7. Parameterisation rules

- Put every drawing-driven number in a single parameter block at the top, with units and source comments.
- Derive dependent values (`DX=L/NSEG`, `Z0=-0.5*(NG-1)*S_G`) rather than repeating numbers.
- Use `*DO, JJ, 1, NG` and `*DO, II, 0, NSEG`; avoid `I`, `J`, `K` as loop variables.
- Use node-number formulas that are easy to audit, e.g. `(JJ-1)*(NSEG+1)+II+1`, and write the formula in a comment.
- After `NUMMRG,NODE`, locate nodes by coordinates (`NODE(x,y,z)`) or by saved components; do not reuse old node numbers.
- Use `*GET` with real node numbers. `NODE,0` is invalid.
- Keep one load case per clearly named block. In ANSYS 18.0, `FDELE,ALL,ALL` removes nodal loads before the next load step.

## 8. Quality gates

### Gate A: intake completeness

- All primary dimensions present or marked assumed.
- Unit system declared.
- Support/bearing layout declared.
- Analysis target and excluded physics declared.

### Gate B: static APDL lint

Run `scripts/apdl_guard.py`. Zero errors required. Warnings reviewed one by one.

### Gate C: solver run

Run `scripts/run_ansys_check.py` with the actual MAPDL path. Zero errors and zero warnings for a clean delivery. A run with warnings may still be acceptable if each warning is explained, but never call it clean.

### Gate D: physics checks

- Reaction sum equals applied load.
- Deflection sign and shape match the structural system.
- Cable/hanger forces are in the expected range and sign.
- Modal frequencies are non-zero and the mode type is identified.
- A mesh or element-order sensitivity check has been done.

### Gate E: reporting

State Given / Assumed / Built / Verified / Not verified. Include the solver release, date, and log path.

## 9. Worked intake: 35 m five-girder bridge

The example BridgeSpec changes the verified 30 m four-girder template to:

- `L = 35.0`, `NG = 5`, `S_G = 2.4`, `B_TOP = 2.4`, `D_G = 1.6`, `T_BOT = 0.22`, `T_WEB = 0.22`, `NSEG = 14`.
- `Z0 = -0.5*(5-1)*2.4 = -4.8 m`; the five girders sit at `z = -4.8, -2.4, 0, 2.4, 4.8 m`.
- Deck width check: `(NG-1)*S_G + 2*edge_overhang = 9.6 + 2.4 = 12.0 m`.
- Diaphragms at `x = 0, 17.5, 35.0 m`; `NSEG=14` makes the midspan station an integer (`7`).
- Total girder concrete area is computed by the section properties; the QA script checks the volume and bearing reactions.

The generator writes the parameter block into the verified template, then the static guard checks the result. The solver run is still required; the generator never claims a run.
