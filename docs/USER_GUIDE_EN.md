# User Guide - ANSYS APDL Bridge Modeling Skill and Atlas

This guide covers installation, the atlas interface, a complete modelling walkthrough with real outputs, the script reference and troubleshooting. The Chinese version is in [USER_GUIDE_zh-CN.md](USER_GUIDE_zh-CN.md).

## 1. What you get

| Component | Path | Audience |
|---|---|---|
| Agent skill | `SKILL.md`, `references/`, `assets/`, `scripts/` | AI agent that writes or reviews APDL |
| Verified APDL templates | `assets/templates/*.inp` | Engineer who needs a known-good starting model |
| Quality tools | `scripts/*.py` | Engineer who wants deterministic checks before spending solver time |
| Verification records | `verification/` | Reviewer who asks "was this actually run?" |
| 3D knowledge atlas | `dist/APDL-Bridge-Atlas-win32-x64/APDL-Bridge-Atlas.exe` | Anyone who wants to browse the knowledge base visually |
| Bibliography | `sources/` | Researcher looking for literature and official documentation |

## 2. Installation

### 2.1 Python tools

Python 3.9 or newer is enough; the scripts use only the standard library.

```bash
cd ANSYS_skill
python scripts/model_qa.py assets/schemas/bridge_spec.example.json --pretty
```

If you plan to re-collect the bibliography, install `requests` (`pip install requests`).

### 2.2 Using the skill in an agent

Copy the repository into the skills directory used by your agent. For WorkBuddy that is either `~/.workbuddy/skills/ansys-apdl-bridge-modeling/` (personal, all projects) or `<project>/.workbuddy/skills/ansys-apdl-bridge-modeling/` (shared with a project). The skill reads `SKILL.md` and loads the reference files it needs.

Minimal set for modelling work: `SKILL.md`, `references/`, `assets/`, `scripts/`. Add `sources/` if the agent should answer literature questions, and `atlas/` if it should point to the atlas.

### 2.3 ANSYS MAPDL

Templates were verified with ANSYS Mechanical APDL 18.0 at:

```
D:\software\installed_files\ANSYS 18.0\ANSYS Inc\v180\ANSYS\bin\winx64\MAPDL.exe
```

`scripts/run_ansys_check.py` uses this path by default. For another installation pass `--mapdl "C:/.../v231/ANSYS/bin/winx64/MAPDL.exe"` or set the environment variable `MAPDL_EXE`.

### 2.4 The atlas

- **Executable**: double-click `dist/APDL-Bridge-Atlas-win32-x64/APDL-Bridge-Atlas.exe`. Nothing is installed, no console appears, no network call is made unless you click an external source link.
- **From source**: `cd atlas && npm install && npm start`
- **Browser**: open `atlas/index.html`. It runs from `file://` because the data is bundled as JavaScript payloads.

## 3. The atlas in detail

### 3.1 Knowledge graph

![Knowledge graph, English](../docs/assets/atlas-graph-en.png)

- **Spheres** are concepts, coloured by group: workflow and domain, bridge typologies, components and boundaries, elements, sections, materials, analysis types, verified pitfalls, verified templates, evidence and sources.
- **Lines** are typed relations: `uses`, `requires`, `verified_by`, `has_pitfall`, `mitigated_by`, `documents`, `alternative_to`, `supported_by`, `contrasts_with`, `links_to`.
- **Left panel**: toggle groups on and off; search across English and Chinese labels, summaries, tags and file paths. Matching nodes are listed below the groups.
- **Detail panel**: the selected node's bilingual title and summary, modelling notes, and for pitfalls a symptom / fix pair with the linter rule that catches it. For templates it shows the measured ANSYS 18.0 results and the APDL file path. Connections are grouped by direction and relation; the bibliography block lists matched records, and source documents are clickable.
- **Toolbar** (top right of the canvas): focus the selected node, cycle label density (neighbours / all / selected only), toggle auto-rotation, reset the view.
- **Mouse and keyboard**: drag to orbit, scroll to zoom, right-drag to pan, click to select, double-click to zoom in. `/` focuses search, `Enter` jumps to the first result, `Esc` clears the selection.

Deep links: `index.html?lang=zh#templates`, `index.html?lang=en&node=pit:loop_index#graph`.

### 3.2 Reading a pitfall node

![Pitfall node](../docs/assets/atlas-node-pitfall.png)

The node `*DO index J breaks POST1 loops` shows what the graph is for: the symptom ("loop body runs once; sums are wrong without any error message"), the fix ("rename loop indices to II, JJ, KK"), the lint rule `G021` that now blocks it, and the two connected nodes: `Static APDL linter` (mitigates) and `Verification and pitfalls` (documents).

### 3.3 Templates

![Templates](../docs/assets/atlas-templates.png)

Each card shows the model, its analysis types, the verified status and the key measured results. `Show in graph` jumps to the template node with its connections. `Copy path` copies the `.inp` path for use in a terminal.

### 3.4 Evidence library

![Evidence library](../docs/assets/atlas-evidence.png)

6,678 records: 4,849 papers and preprints, 45 Ansys documentation entries, 1,784 books, codes and manuals. Filters cover record type, year, language and open access. Each card links to the landing page, the open-access PDF and the DOI when present.

The library is metadata. It tells you where to look; it does not claim that every record was read.

### 3.5 Chinese interface

![Chinese interface](../docs/assets/atlas-graph-zh.png)

The language toggle is in the top-right corner. The choice is stored locally and restored at the next start. Everything switches: interface, group names, node labels, summaries, modelling notes, symptoms and fixes, templates and guide.

## 4. Walkthrough: a 35 m five-girder bridge

This walkthrough uses only files in the repository and reproduces the numbers recorded in `verification/`.

### Step 1 - Write the BridgeSpec

`assets/schemas/bridge_spec.example.json` describes a 35 m simply supported bridge with five T-girders at 2.5 m, a 12 m deck, 1.6 m girder depth, 0.25 m web, three diaphragm stations and C50 concrete. Key fields:

```json
"typology": { "family": "grillage", "spans_m": [35.0], "total_length_m": 35.0, "deck_width_m": 12.0 },
"girders": { "count": 5, "spacing_m": 2.5, "edge_overhang_m": 1.0, "depth_m": 1.6,
             "web_thickness_m": 0.25, "bottom_flange_width_m": 0.6, "bottom_flange_thickness_m": 0.2,
             "top_flange_width_m": 2.5, "top_flange_thickness_m": 0.18 },
"supports": { "scheme": "simple", "bearing_type": "elastomeric", "bearings_per_support_line": 5,
              "restraints": ["UY", "UZ"], "longitudinal_fixed_count": 1 }
```

### Step 2 - Run the QA gate

```bash
python scripts/model_qa.py assets/schemas/bridge_spec.example.json
```

```
[PASS] assets/schemas/bridge_spec.example.json: 0 errors, 0 warnings
  INFO    Q078 supports.longitudinal_fixed_count: 1 fixed bearing(s) over 2 support lines; all remaining bearings must be free in X (sliding).
  INFO    Q082 supports.bearing_type: Elastomeric bearings modelled as rigid restraints. If bearing deformation matters, switch to the spring scheme (template 07).
  derived:
    unit_set: SI (m, N, kg, Pa, m/s2)
    span_sum_m: 35.0
    edge_overhang_from_width_m: 1.0
    span_depth_ratio: 21.88
    section: {'area_m2': 0.875, 'centroid_from_bottom_m': 1.0726, 'Iyy_m4': 0.26009, 'Izz_m4': 0.23956, 'web_depth_m': 1.22}
    self_weight: {'per_girder_N_m': 21459.4, 'total_girders_N': 3755390.6, 'support_line_reaction_N': 1877695.3, ...}
```

Check the derived numbers against the drawing before going further. Here the section area 0.875 m2 and Iyy 0.260 m4 are the quantities the equivalent I-section in the APDL model will reproduce.

### Step 3 - Generate the APDL

```bash
python scripts/generate_bridge_model.py assets/schemas/bridge_spec.example.json \
    -o verification/generated_grillage_example.inp \
    --report verification/generated_grillage_example.report.json
```

```
wrote verification\generated_grillage_example.inp (151 lines)
```

The generated file keeps the verified pattern: `/BATCH` on line 1, cubic `BEAM188`, equivalent `SECTYPE,BEAM,I`, diaphragms at stations `0`, `NSEG/2`, `NSEG`, one fixed bearing, `ACEL,0,GRAV,0`, explicit reaction summation and modal extraction. Note the midspan node is computed with `NINT(0.5*(NG-1))` because APDL division is floating point and `5/2` is `2.5`.

### Step 4 - Lint and solve

```bash
python scripts/apdl_guard.py verification/generated_grillage_example.inp
python scripts/run_ansys_check.py verification/generated_grillage_example.inp \
    --json verification/generated_grillage_example.verification.json --timeout 240
```

```
[PASS] verification\generated_grillage_example.inp: 151 lines, 113 commands, 0 errors, 0 warnings
[VERIFIED          ] generated_grillage_example.inp: lint 0E/0W, solver errors=0 warnings=0 completed=True
```

Parsed results:

| Parameter | Value | Interpretation |
|---|---|---|
| `UY_MID` | -0.05333 m | midspan deflection of the middle girder |
| `RY_LEFT` | 1,988,057.81 N | left support-line reaction |
| `RY_RIGHT` | 1,988,057.81 N | right support-line reaction, symmetric |
| `TVOL` | 162.125 m3 | girders 153.125 m3 + diaphragms 9.0 m3 |
| `F1` / `F2` / `F3` | 2.045 / 2.373 / 2.685 Hz | first three natural frequencies |

Equilibrium check by hand: `162.125 m3 * 2500 kg/m3 * 9.81 m/s2 = 3,976,116 N`, and `2 * 1,988,057.81 = 3,976,115.6 N`. The reaction sum equals the self weight to rounding. A simple beam estimate for one girder, `5*w*L^4/(384*E*I)` with the girder weight alone, gives 49.5 mm; the model gives 53.3 mm because the middle girder carries more than an equal share and includes diaphragm weight and shear deformation. Both signs and magnitudes are consistent.

### Step 5 - Switch the bearings to springs

Change two fields in the spec and regenerate:

```json
"supports": { "scheme": "spring", "vertical_stiffness_N_m": 2.0e9 }
```

```
wrote verification\generated_grillage_spring.inp (187 lines)
assumptions made by the generator:
  - horizontal bearing stiffness not given: assumed 0.1*K_V = 2.000e+08 N/m.
  - transverse bearing stiffness not given: assumed 0.1*K_V = 2.000e+08 N/m.
[VERIFIED          ] generated_grillage_spring.inp: lint 0E/0W, solver errors=0 warnings=0 completed=True
```

| Parameter | Rigid bearings | Spring bearings |
|---|---|---|
| `UY_MID` | -0.05333 m | -0.05353 m |
| `UY_BEAR` | 0 | -0.0001876 m |
| `F1` / `F2` / `F3` | 2.045 / 2.373 / 2.685 Hz | 2.369 / 2.679 / 2.789 Hz |

The midspan deflection increases by 0.20 mm, essentially the bearing settlement of 0.188 mm, and the frequencies rise because the springs add horizontal and transverse restraint. The settlement also matches the hand check: `3,976,116 N / (10 bearings * 2.0e9 N/m) = 0.199 mm` for an equal share, 0.188 mm with the actual distribution.

This is the intended use of the tools: change one physical assumption, regenerate, re-verify, compare.

## 5. Working with the skill

### 5.1 Modes

| Mode | Example request | What the agent does |
|---|---|---|
| `new_model` | "Build a 3x30 m continuous box girder from this drawing" | BridgeSpec, QA gate, idealisation, template adaptation, lint, solver run, report |
| `review` | "Check this APDL file before I submit it" | lints, maps findings to pitfalls, checks idealisation against the question |
| `debug` | "Small pivot in UZ / zero-frequency modes / deflection 5 m" | matches symptom to the pitfall catalogue, proposes the minimal fix, re-verifies |
| `analysis` | "Add a moving load influence line" | selects the analysis recipe, checks preconditions (PSTRES, load stepping), extracts results |

### 5.2 What a good answer looks like

The agent separates:

- **Given** - values from the drawing or text with a reference;
- **Assumed** - values it had to choose, each with a reason and a sensitivity check;
- **Built** - idealisation, elements, sections, supports, loads;
- **Verified** - what was actually run, on which release, with which warnings, and which checks passed;
- **Not verified** - physics outside the model's scope.

If an answer claims "verified" without naming the solver log or the extracted quantities, treat it as unverified.

### 5.3 Prompts that work well

- "Here is the general arrangement and girder section (attached). Build the grillage model, list every assumed value, and run static plus 10 modes."
- "The client requires bearing settlements below 0.5 mm. Starting from this spec, compare rigid bearings and K_V = 2e9 N/m and show the difference."
- "This suspension bridge model gives 4.9 m sag. Diagnose it before changing anything."
- "We need the first 20 modes and the lateral mode participation. Use template 03 as the baseline."

## 6. Script reference

### 6.1 `model_qa.py`

```
python scripts/model_qa.py SPEC.json [--pretty] [--json REPORT.json] [--quiet]
```

Checks: schema tag; unit set coherence (SI, mm-N-t-MPa, m-kN-t-kPa); span sum versus total length; girder count and spacing against deck width; edge overhang; depth, web and flange sanity; span/depth ratio; effective flange width versus spacing; diaphragm depth versus girder depth; material ranges for E, nu and density; support scheme, bearing count, vertical restraint, longitudinal fixity, spring stiffness range; self-weight flag and gravity; analysis requests; mesh element count (minimum 8, even, integer); open items present. Exit code 1 when any error is found.

### 6.2 `apdl_guard.py`

```
python scripts/apdl_guard.py FILE.inp [FILE2.inp ...] [--templates] [--json REPORT.json] [--quiet]
```

| Rule | Severity | Check |
|---|---|---|
| G001 | error | `/BATCH` is the first command and appears once |
| G010-G012 | warning | missing `/PREP7`, `SOLVE` or `FINISH` |
| G020-G023 | error | `*DO` field count, unbalanced `*DO`/`*ENDDO` and `*IF`/`*ENDIF`, `*IF` without `THEN` |
| G021 | error / warning | loop index `J` (error anywhere), `I`/`K` in POST1 (warning) |
| G024 | error | bare `IF` |
| G025 | error | `*GET,...,NODE,0,...` |
| G026 | error | `*CFOPEN` extension placed in the directory field |
| G027 | warning | `*STATUS` with more than one parameter |
| G028 | error | `INT()` used as a function |
| G030 | error | `ANTYPE,BUCKLE` without a prior static `PSTRES,ON` pass |
| G031 | warning | non-zero `ACEL` in a modal analysis |
| G032 | warning | `*VWRITE` inside a `*DO` loop |
| G033 | warning | `NUMMRG` before elements exist |
| G034 | warning | `PSTRES,ON` modal after a `NLGEOM,ON` static step |
| G035 | warning | `COMBIN14` without `KEYOPT(2)` |
| G036 | error | `BEAM188/189` with real constants but no `SECTYPE` |
| G040 | warning | command not in the verified allow-list |

A clean lint is necessary, not sufficient: it cannot check geometry, units or equilibrium.

### 6.3 `generate_bridge_model.py`

```
python scripts/generate_bridge_model.py SPEC.json -o MODEL.inp [--report REPORT.json] [--force]
```

Scope: family `grillage`, single span, SI units, `scheme` in `simple`, `spring`, `fixed`. The generator adjusts `elements_per_span` to an even number divisible by `(diaphragm stations - 1)` so diaphragm stations fall on nodes, and reports the adjustment. Assumed stiffnesses for spring bearings (`0.1*K_V` for horizontal and transverse when not given) are written into the APDL header comments and the report. `--force` generates despite QA errors (not recommended; the report keeps the errors).

### 6.4 `run_ansys_check.py`

```
python scripts/run_ansys_check.py FILE.inp [--json OUT.json] [--mapdl PATH] [--timeout 240]
python scripts/run_ansys_check.py --templates --json verification/templates
```

Status values: `lint_failed`, `mapdl_not_found`, `run_failed`, `solver_errors`, `ran_with_warnings`, `verified`. Only `verified` means completed with zero errors and zero warnings. The JSON record contains the input SHA-256, the lint findings, the solver exit code, the parsed `*STATUS` parameters and up to five error samples.

### 6.5 `tools/build_atlas_data.py`

```
python tools/build_atlas_data.py
```

Merges `tools/atlas_kg_core.py`, `atlas_kg_typologies.py`, `atlas_kg_analysis.py` and `atlas_kg_pitfalls.py`; adds a node per referenced document; drops dangling edges; computes the deterministic 3D layout; attaches up to six bibliography records per node by keyword score; writes `atlas/data/knowledge_graph.json`, `knowledge_graph.js` and `sources.js`.

## 7. Extending the knowledge base

### 7.1 Add a template

1. Copy the closest verified template, adapt geometry and supports.
2. Add the verification block at the top (units, axes, idealisation, scope).
3. `python scripts/apdl_guard.py new.inp` until clean.
4. `python scripts/run_ansys_check.py new.inp --json verification/templates/new.json` until `verified`.
5. Add a `tpl(...)` entry in `tools/atlas_kg_pitfalls.py` and edges to the typology and analysis nodes.
6. `python tools/build_atlas_data.py`, then `npm run package` in `atlas/` if the EXE should include it.

### 7.2 Add a graph node

Append an `add(N(...))` call in the matching `tools/atlas_kg_*.py` module. Fields: id, type, English and Chinese label, summary and detail, references, templates, tags, optional `extra` (symptom, fix, guard, results). Add edges with `L(source, target, type)`. Rebuild with `python tools/build_atlas_data.py`.

### 7.3 Rebuild the executable

```bash
cd atlas
npm install
npm run package
```

`electron/build.js` copies the installed Electron runtime from `node_modules/electron/dist`, renames `electron.exe` to `APDL-Bridge-Atlas.exe` and places the atlas sources in `resources/app`. No network access is needed once Electron is installed.

## 8. Troubleshooting

| Symptom | Likely cause | Action |
|---|---|---|
| `ANSYSLI exited or could not read server port` | transient licence or licence manager issue | rerun once; if it repeats, check the licence service before touching the model |
| `/BATCH` ignored warning | `/BATCH` not on line 1 | move it to the first line |
| Small pivot in `ROTX` | single spine with no torsional restraint | restrain `ROTX` at supports or use a two-girder grillage |
| Small pivot in `UZ` on a truss | top bracing not connected to supported nodes | add end portal diagonals |
| Deflection exactly zero | wrong node id (for example floating-point `NG/2`) | compute the node id with `NINT` and check it in the log |
| Deflection several times too large | linear `BEAM188` or swapped section axes | `KEYOPT(3)=3`, 8-12 elements per span, `SECDATA,depth,width` |
| 4.9 m sag on a suspension bridge | `NLGEOM` off | `NLGEOM,ON`, `NSUBST,20,100,10`, `AUTOTS,ON` |
| Modal error after nonlinear static | `PSTRES` modal directly after `NLGEOM` | add a linear static `PSTRES,ON` pass with `NLGEOM,OFF` |
| `ANTYPE,BUCKLE` error about `.esav` | no prestress pass | static `PSTRES,ON` first |
| `No dimensions set for parameter= INT` | `INT()` is not an APDL function | use `NINT()` |
| `run_ansys_check` says `mapdl_not_found` | default path differs on this machine | pass `--mapdl` or set `MAPDL_EXE` |
| Atlas window stays black on a virtual machine | no GPU acceleration | the app uses software WebGL automatically; update graphics drivers or run in a browser |
| `Electron` starts as plain Node | `ELECTRON_RUN_AS_NODE=1` set in the environment | unset it before running `npm start` |

## 9. Before and after

| Problem with unchecked LLM-generated APDL | What this package does |
|---|---|
| Commands or KEYOPT values that do not exist in the installed release | allow-list linter plus verified command cards; unknown commands are flagged before the solver sees them |
| Geometry that looks like the drawing but has swapped section axes or wrong spacing | BridgeSpec derived quantities (area, Iyy, overhang, spacing closure) checked before APDL exists |
| A model that runs but silently returns zero deflection | explicit node-id computation, reaction sums and equilibrium checks in the templates and the verification record |
| "Verified" claims without evidence | verification records bound to the input hash; status `verified` requires 0 errors and 0 warnings |
| Knowledge that cannot be traced | 122-node graph linking typologies, elements, analyses, pitfalls, templates and 6,678 bibliographic records |
| The same mistake returning in the next session | 20 pitfalls encoded as linter rules, generator guards or template conventions |
