---
name: ansys-apdl-bridge-modeling
description: Build, review, debug, and verify ANSYS Mechanical APDL models of bridges from drawings, text descriptions, tables, or existing command streams. Covers girder, slab, box-girder, composite, truss, arch, cable-stayed, suspension, rigid-frame, curved/skew, railway, and pedestrian bridges; static, modal, buckling, moving-load, thermal, seismic, wind, cable, prestress, staged-construction, and nonlinear analyses. Use when the user mentions ANSYS APDL, bridge modeling, 桥梁建模, APDL 命令流, 图纸建模, 有限元模型, 移动荷载, 模态分析, 屈曲分析, or asks why an APDL bridge model fails or disagrees with drawings.
license: MIT
compatibility: Agent Skills format; ANSYS Mechanical APDL 18.0-2025R2. Verified templates were run in ANSYS 18.0.
---

# ANSYS APDL Bridge Modeling

A evidence-controlled workflow for turning a real bridge into a defensible APDL model. The goal is not to emit plausible-looking commands. The goal is a model whose geometry, supports, sections, loads, and results can be traced to the input and checked independently.

## Core stance

- **Never invent an APDL command, field order, or KEYOPT value.** If a command is not in the verified command cards, say so and check the local ANSYS Help before using it.
- **Never claim ANSYS verification without a solver log.** Static linting is not a run. A run with warnings is not a clean run. State the exact ANSYS release and what was actually executed.
- **Never fill a missing drawing dimension by "engineering intuition" without marking it as an assumption.** Missing span, depth, bearing layout, tendon force, or unit must be listed as an open item.
- **Global models and local models have different jobs.** A spine/grillage model is not evidence for local stress, fatigue, anchorage, or weld checks. Say what the model can and cannot answer.
- **Use SI internally unless the source uses another unit system.** If kNN, mm, t, or MPa are used, record the complete coherent set and do not mix sets.

## Workflow

### 1. Classify the request

Route to one of four modes and load the matching references:

| Mode | Typical request | Read first |
|---|---|---|
| `new_model` | Build a model from a drawing, table, or description | `references/01_workflow_and_drawing_intake.md`, `references/03_elements_and_sections.md`, `references/04_bridge_typologies.md` |
| `review` | Check an existing APDL file or modelling strategy | `references/07_verification_and_pitfalls.md`, `references/08_command_cards.md` |
| `debug` | Solver error, singular pivot, wrong deflection, zero-frequency modes | `references/07_verification_and_pitfalls.md`, `references/05_loads_analysis_fields.md` |
| `analysis` | Add modal, buckling, moving load, seismic, thermal, cable, or staged analysis | `references/05_loads_analysis_fields.md`, `references/04_bridge_typologies.md` |

For evidence questions, read `references/09_evidence_and_sources.md`. The searchable bibliography is in `sources/sources.jsonl` (6,678 records) and `sources/sources.bib`.

### 2. Convert the input into a BridgeSpec

Do not write APDL until the model basis is explicit. Create a JSON file using `assets/schemas/bridge_spec.example.json` as the template. At minimum record:

- **Units**: length, force, mass, stress, acceleration.
- **Topology**: bridge family, span layout, total length, deck width, skew/curvature, girder count and spacing, tower/pylon/arch geometry.
- **Sections**: every structural member, dimensions, and whether the section is the real shape or an equivalent section.
- **Materials**: `E`, `nu`, density, thermal expansion, nonlinear parameters, and source.
- **Supports**: bearing type, fixed/free directions, bearing stiffness, pier/abutment fixity, soil springs.
- **Connections**: rigid, pinned, elastic, contact, composite slip, cable-deck anchors, diaphragms.
- **Loads**: self-weight, superimposed dead load, traffic, prestress, thermal, seismic, wind, construction stages.
- **Analysis**: analysis type, number of modes, load cases/combinations, output quantities.
- **Open items**: every unknown with a proposed sensitivity check.

If the user supplies a PDF or image drawing, extract dimensions into a table and cite the sheet/detail for each value. If text conflicts with a drawing, stop and ask which governs. If the request is a quick concept model, state that dimensions are assumed and list them.

Run the deterministic QA gate:

```bash
python scripts/model_qa.py assets/schemas/bridge_spec.example.json --pretty
```

Fix all `error` findings before generating APDL. Review every `warning`.

### 3. Choose the idealisation deliberately

Use the simplest model that can answer the question, and write down what it cannot do.

| Question | Preferred idealisation | Avoid |
|---|---|---|
| Global girder forces, load distribution, influence lines | Grillage / beam grillage with diaphragms; spine with rigid links for single-box | Solid model of the whole bridge |
| Box-girder distortion, shear lag, cantilever slab, diaphragms | Shell model (`SHELL181`/`SHELL281`) with webs, slabs, diaphragms | Single spine beam for local stresses |
| Truss / arch / cable-stayed / suspension global behaviour | `BEAM188` + `LINK180` (cables/truss) with explicit bracing and tower/deck connectivity | Beam-only model without lateral system |
| Bearing, expansion joint, anchorage, wheel contact, local buckling | Local `SOLID185`/`SOLID186`/`SHELL181` submodel driven by global displacements | Coarse global beam model |
| Cable sag and flexible suspension system | `LINK180` with `NLGEOM,ON`; prestressed modal via a separate linear `PSTRES,ON` pass | Linear static with straight cables only |
| Eigen-buckling of pier/arch/tower | `BEAM188` + static `PSTRES,ON` pass + `ANTYPE,BUCKLE` | `ANTYPE,BUCKLE` without `.esav` prestress |
| Elastomeric bearings | Coincident-node `COMBIN14` springs, three DOF types per bearing | `CP` coupling all DOF (makes a rigid bearing) |
| Bearing friction/sliding, contact, uplift | `CONTA174`/`TARGE170`, `COMBIN39`, or `MPC184` depending on mechanism | Linear springs claimed to capture friction |

Record the chosen idealisation, element types, DOF set, and excluded physics in the model basis.

### 4. Build with verified patterns

Prefer a verified template in `assets/templates/` when the bridge family matches:

| Template | What it demonstrates | ANSYS 18.0 status |
|---|---|---|
| `01_simply_supported_grillage.inp` | 4-girder T-beam grillage, effective slab flange, diaphragms, simple bearings, static + modal | Verified, 0 errors / 0 warnings |
| `02_continuous_box_girder_shell.inp` | 3-span single-cell box girder with cantilevers, webs, bottom slab, end diaphragms, bearings | Verified, 0 errors / 0 warnings |
| `03_cable_stayed_bridge.inp` | Single-pylon cable-stayed spine, concrete pylon, 8 LINK180 stays, rigid deck-pylon joint | Verified, 0 errors / 0 warnings |
| `04_arch_bridge.inp` | Two-rib parabolic deck arch, spandrel columns, edge girders, cross beams, pinned springings | Verified, 0 errors / 0 warnings |
| `05_suspension_bridge.inp` | Two cable planes, hangers, edge girders, portal towers, NLGEOM static + prestressed modal | Verified, 0 errors / 0 warnings |
| `06_truss_bridge.inp` | 3D through-truss, lateral X-bracing, end portal diagonals, pin/roller supports, live patch load | Verified, 0 errors / 0 warnings |
| `07_elastomeric_bearing_springs.inp` | Four bearings with coincident-node `COMBIN14` UX/UY/UZ springs | Verified, 0 errors / 0 warnings |
| `08_pier_buckling.inp` | Cantilever pier eigen-buckling, Euler benchmark within 0.1% | Verified, 0 errors / 0 warnings |
| `09_moving_load_influence.inp` | Moving unit load, 21 load steps, CSV influence line, analytic peak check | Verified, 0 errors / 0 warnings |

To adapt a template to a new structure, edit a BridgeSpec JSON and run:

```bash
python scripts/model_qa.py assets/schemas/bridge_spec.example.json
python scripts/generate_bridge_model.py assets/schemas/bridge_spec.example.json -o generated_bridge.inp --report generated_bridge_report.json
python scripts/apdl_guard.py generated_bridge.inp
```

The generator substitutes only declared parameters. It does not invent geometry. If the new bridge does not fit a template, build from the command cards and validate every block.

Mandatory conventions for new APDL:

- Put `/BATCH` on the first line of a batch input. A comment before `/BATCH` causes it to be ignored.
- Use `II`, `JJ`, `KK` for `*DO` indices, not `I`, `J`, `K`; `J` collided with an internal parameter in POST1 in the verified run.
- Use `*IF, val1, OP, val2, THEN` / `*ELSEIF` / `*ELSE` / `*ENDIF`. Bare `IF` is not an APDL conditional.
- `*GET, par, NODE, 0, ...` is invalid; use a real node number or `NODE(x,y,z)`.
- `*STATUS` prints one parameter reliably; use one `*STATUS` per parameter.
- Write arrays with a single `*VWRITE, ARR(1), ...` and a format line; do not put `*VWRITE` inside a `*DO` over array indices.
- `*CFOPEN,name,csv` puts the extension in the second field, not the third.
- For BEAM188/189 use `SECTYPE` + `SECDATA` + `SECNUM`; real constants are ignored.
- For `SECTYPE,,BEAM,RECT`, `B` is along local y and `H` along local z. With default orientation on a horizontal beam, local y is vertical, so `SECDATA,depth,width` is needed for strong-axis bending. This was verified with a cantilever benchmark.
- For `SECTYPE,,BEAM,I`, `SECDATA,W1,W2,W3,t1,t2,t3`; W3 is overall depth and t3 is web thickness. Use symmetric flanges unless the asymmetric top/bottom order has been checked in local Help.
- `COMBIN14` with `KEYOPT(2) > 0` is a single-DOF spring whose nodes are normally coincident; `KEYOPT(2)` selects 1=UX, 2=UY, 3=UZ, 4=ROTX, 5=ROTY, 6=ROTZ, 7=PRES, 8=TEMP. `KEYOPT(3)=0` is longitudinal, `1` is torsional.
- `ACEL` body force is `-rho * a`. With Y up, `ACEL,0,+g,0` loads downward. This sign was verified by reaction and displacement reversal.
- Suspension/cable models need `NLGEOM,ON` for static sag. In ANSYS 18.0 a prestressed modal solve cannot directly follow `NLGEOM,ON`; re-solve a linear static case with `PSTRES,ON`, then run modal with `PSTRES,ON`.
- Eigen-buckling needs a prior static solve with `PSTRES,ON`; then `ANTYPE,BUCKLE`, `BUCOPT,LANB,n`, `MXPAND,n`, `SOLVE`.
- Single-spine models have no independent torsional restraint. Constrain `ROTX` at supports or use a two-girder/shell model before modal or lateral analysis.
- Truss models need a closed lateral load path: top bracing alone is a mechanism unless portal diagonals or cross frames connect it to the supported bottom chord.
- Merging coincident nodes with `NUMMRG,NODE` renumbers nodes; do it after element creation and do not rely on old node IDs afterwards.

### 5. Validate before delivering

Run the static gate, then the solver if available:

```bash
python scripts/apdl_guard.py generated_bridge.inp --json guard_report.json
python scripts/run_ansys_check.py generated_bridge.inp --json generated_bridge.verification.json --mapdl "C:/ANSYS Inc/v180/ANSYS/bin/winx64/MAPDL.exe"
```

`run_ansys_check.py` reports the real exit status, warning count, error count, and parameters. If ANSYS is unavailable, say "not solver-verified" and list the exact command the user should run.

For every delivered model, check:

1. **Units**: one coherent set; report the set.
2. **Equilibrium**: sum of reactions equals applied load including self-weight; compare using `ETABLE,EVOL,VOLU` or a mass summary. In verified models, reaction sums matched `volume * density * g + point loads` to rounding.
3. **Deformation shape**: sagging, uplift, cable tension, and bearing movement agree with the structural system.
4. **Modal sanity**: no spurious zero modes; report frequencies and whether they are lateral, vertical, torsional, or local. Check participation for the direction of interest.
5. **Mesh/section sensitivity**: rerun with finer mesh or a different element order (`KEYOPT(3)`), or compare with a hand formula.
6. **Assumptions**: list every unknown and its effect.

### 6. Deliver a reproducible package

Return or save:

- `bridge_spec.json` (input and assumptions)
- `model.inp` (parameterised APDL)
- `guard_report.json` (static gate)
- `ansys_run.json` and solver `.out` (if run)
- `model_basis.md` (idealisation, limitations, verification table)
- open items and recommended next analysis

## Key verified findings

These are worth repeating because they are common LLM failure modes:

1. **A single linear BEAM188 cantilever gave 1.87x the Timoshenko tip deflection**; cubic `KEYOPT(3)=3` gave the correct value. Do not use one linear beam element for a member with a moment gradient.
2. **`RECT` section axes are not intuitive**: a 0.2 x 0.3 section loaded vertically deflected as the weak axis until `SECDATA` was swapped to `0.3,0.2`. Always confirm local y/z and run a cantilever sanity check.
3. **`ACEL,0,-g,0` with Y up produced upward deflection and downward reactions**; flipping to `+g` produced the correct downward deflection and upward reactions.
4. **Using `J` as the POST1 reaction-sum loop index executed only one pass**; renaming to `JJ` produced the correct 2,653,298 N total reaction matching `108.1875 m3 * 2500 kg/m3 * 9.81 m/s2`.
5. **A single-spine simply supported beam modal solve failed with a small ROTX pivot** until torsional restraint was added; a line of beams on one bearing line cannot resist twist.
6. **A through-truss with top X-bracing still had a UZ mechanism** until end portal diagonals tied the top lateral system to the bottom chord.
7. **A suspension bridge without `NLGEOM,ON` showed metre-level midspan sag**; nonlinear static reduced it, and a separate linear `PSTRES,ON` pass was required before modal in ANSYS 18.0.
8. **Eigen-buckling failed with "esav needed for prestress effects"** until a static `PSTRES,ON` pass was added. The resulting load factor was 16.3288 versus Euler 16.34.

## Reference map

| File | Contents |
|---|---|
| `references/01_workflow_and_drawing_intake.md` | Drawing intake table, BridgeSpec, idealisation selection, QA gates |
| `references/02_apdl_foundations.md` | Language rules, parameters, macros, units, `*GET`, `*VWRITE`, batch conventions |
| `references/03_elements_and_sections.md` | Element selection matrix, BEAM/SHELL/SOLID/LINK/COMBIN/MPC, sections, offsets, orientation |
| `references/04_bridge_typologies.md` | Typology-by-typology modelling recipes and failure modes |
| `references/05_loads_analysis_fields.md` | Static, modal, buckling, moving load, seismic, thermal, wind, cable, prestress, staged, fatigue, soil |
| `references/06_connections_bearings_boundaries.md` | Bearings, diaphragms, rigid/pinned/elastic links, contact, constraints, supports |
| `references/07_verification_and_pitfalls.md` | Verification checklist, benchmarks, error-to-cause table, real ANSYS findings |
| `references/08_command_cards.md` | Verified command cards with syntax and pitfalls |
| `references/09_evidence_and_sources.md` | Source coverage, evidence levels, how to use the 6,678-record catalogue |

## Scripts and assets

| Path | Purpose |
|---|---|
| `scripts/apdl_guard.py` | Static APDL linter: /BATCH placement, control-flow balance, *GET/*CFOPEN/*VWRITE misuse, loop-index collisions, INT(), missing prestress before buckling, COMBIN14 KEYOPT(2), command allow-list. Exit 1 on errors. |
| `scripts/model_qa.py` | BridgeSpec unit/geometry/section/support/material checks plus derived section properties, self weight and support-line reaction. Errors block generation. |
| `scripts/generate_bridge_model.py` | Emit a single-span SI grillage (simple / spring / fixed bearings) from a BridgeSpec, with a Given/Assumed/Open-items report. Refuses non-SI, multi-span or non-grillage specs. |
| `scripts/run_ansys_check.py` | Lint, run local MAPDL in batch, write a verification JSON bound to the input SHA-256. Status is `verified` only for 0 errors and 0 warnings. |
| `tools/run_ansys.py` | Low-level MAPDL batch runner used by the check script |
| `tools/collect_sources.py` | Bibliography collector (OpenAlex + curated entries) |
| `tools/build_atlas_data.py` | Build `atlas/data/knowledge_graph.json` from `tools/atlas_kg_*.py` |
| `assets/templates/*.inp` | 9 solver-verified APDL templates |
| `assets/schemas/bridge_spec.example.json` | Worked BridgeSpec for a 5-girder 35 m bridge |
| `atlas/` | Offline bilingual 3D knowledge graph (122 nodes, 309 links), template gallery, evidence library, guide. Desktop build in `dist/APDL-Bridge-Atlas-win32-x64/APDL-Bridge-Atlas.exe` |
| `verification/` | Verification records (`templates/*.json`), solver logs (`logs/*.out`), generated example models |
| `sources/` | 6,678-record bibliography in JSONL, CSV, BibTeX, RIS |

## Final answer rules for the agent

When answering a user, always separate:

- **Given** (from the drawing/text, with sheet reference)
- **Assumed** (with reason and sensitivity)
- **Built** (idealisation, element types, section/support/load choices)
- **Verified** (static gate, solver status and release, equilibrium/modal checks)
- **Not verified / outside scope** (local stress, buckling, fatigue, wind, etc.)

Do not present a model as "accurate" or "validated" beyond what the checks support.
