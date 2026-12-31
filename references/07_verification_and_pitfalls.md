# 07. Verification, benchmarks, and pitfalls

## 1. What "verified" means in this skill

Three different levels must not be conflated:

| Level | Meaning | Evidence |
|---|---|---|
| **Metadata-verified source** | Bibliographic record exists in OpenAlex/Crossref or is official documentation | DOI/URL, title, authors, year |
| **Static-gated APDL** | Passes `apdl_guard.py` with no errors | `guard_report.json` |
| **Solver-verified model** | Executed in a stated ANSYS release with zero errors and warnings; results checked | `.out`, `.err`, `ansys_run.json`, verification table |

A model can be static-gated and still physically wrong. A solver run can have zero errors and still be wrong because of a swapped section axis. Always report the highest level actually reached.

## 2. Verified template results (ANSYS 18.0, 2026-12-31)

All nine templates were executed with `MAPDL.exe` Release 18.0, Build 18.0, Windows x64, in batch mode. Every run reported zero errors and zero warnings.

| Template | Key result | Equilibrium / benchmark | Modal / stability |
|---|---|---|---|
| `01_simply_supported_grillage` | Midspan `UY = -27.21 mm` | Volume `108.1875 m3`; total reaction `2,653,298.4 N` = `108.1875*2500*9.81` | `f1=2.759`, `f2=3.251`, `f3=3.570 Hz` |
| `02_continuous_box_girder_shell` | Central-span midspan `UY = -3.395 mm` | Volume `720.48 m3`; reaction sum `17,669,772 N` = `720.48*2500*9.81` | `f1=5.757`, `f2=8.017`, `f3=9.535 Hz` |
| `03_cable_stayed_bridge` | Deck at 50 m from pylon `UY = -53.56 mm`; pylon top `UX = -0.94 mm` | 8 cables in tension `316.8-800.2 kN`; 20 modes `0.107-1.634 Hz` | Lateral-dominant mode 5 at `0.422 Hz`, 99.98% Z effective mass |
| `04_arch_bridge` | Crown `UY = -2.233 mm`; quarter-point `UY = -9.544 mm` | Volume `583.205 m3`; reaction sum `14,303,108 N` = `583.205*2500*9.81` | `f1=0.394`, `f2=0.846`, `f3=1.462 Hz` |
| `05_suspension_bridge` | Midspan `UY = -0.731 m`; quarter `-0.395 m`; tower top `UX = 0.0917 m` | Nonlinear static `NLGEOM,ON`; total reaction `228,023,873 N` matches mass summary | `f1=0.173`, `f2=0.228`, `f3=0.231 Hz`; prestressed modal after separate linear `PSTRES,ON` pass |
| `06_truss_bridge` | Midspan `UY = -82.60 mm` under self-weight + 1 MN patch | Volume `12.0619 m3`; reaction sum `1,928,873 N` = member weight `928,873 N` + `1,000,000 N` | `f1=1.949`, `f2=3.168`, `f3=4.164 Hz` |
| `07_elastomeric_bearing_springs` | Midspan `UY = -50.41 mm`; bearing `UY = -0.2340 mm` | Reaction sum `1,872,174 N`; bearing settlement matches `W/(4*K_V)` | `f1=2.563`, `f2=3.216`, `f3=3.681 Hz` |
| `08_pier_buckling` | First buckling factor `16.3288` | Euler cantilever `pi^2 EI/(4H^2) = 16.34`; error 0.07% | Second factor identical (square section, two orthogonal modes) |
| `09_moving_load_influence` | Peak midspan deflection `-0.04673 m` under 1 MN at x=10 m | Euler-Bernoulli peak `-0.04650 m`; difference 0.49% | Left reaction decreases linearly from 1.0 MN to 0 |

Notes:

- The grillage deflection includes shear deformation and the effective-flange I-section; it is not expected to match a simple Euler-Bernoulli beam exactly. The reaction sum is the primary equilibrium check.
- The suspension template is deliberately flexible (200 m main span, 20 m sag, two 0.20 m2 cables, 0.731 m midspan dead-load deflection = L/274). It is a verification model, not a design. Its purpose is to demonstrate `NLGEOM,ON`, cable/hanger topology, and the prestressed-modal sequence.
- The cable-stayed template is a single-spine model. Its first 20 modes are lateral/torsional/local; do not use it for flutter or torsional design.
- The buckling factor is an elastic eigenvalue for a perfect cantilever. It is a benchmark, not a design buckling strength.

## 3. Benchmarks to run before trusting a new model

### 3.1 Cantilever beam

- Geometry: `L=1 m`, `RECT 0.3 x 0.2 m` (depth x width), `E=2.1e11 Pa`, `nu=0.3`, tip load `1000 N` downward.
- Timoshenko estimate: `PL^3/(3EI) + PL/(kGA)` with `I=0.2*0.3^3/12=4.5e-4 m4`, `A=0.06 m2`, `G=E/(2(1+nu))=8.08e10 Pa`, `k≈5/6`: about `3.82e-6 m`.
- Verified ANSYS 18.0 cubic BEAM188 one element: `3.772e-6 m`. Linear BEAM188 one element: `6.580e-6 m` (too flexible). Weak-axis section (`SECDATA,0.2,0.3`): `8.182e-6 m`.

This single benchmark catches section axis errors, shape-function errors, and unit errors.

### 3.2 Simply supported beam with a central point load

- `delta = PL^3/(48EI)`.
- Compare with the moving-load template or a static point-load model. In the verified influence-line run, the peak was 0.49% above the Euler-Bernoulli value, consistent with shear deformation.

### 3.3 Cantilever pier buckling

- `Pcr = pi^2 EI/(4H^2)` for fixed-free.
- Verified `16.3288` vs `16.34` for `H=30 m`, `1.2 x 1.2 m` concrete pier, `E=3.45e10 Pa`.

### 3.4 Bearing spring

- `delta = P/K_V`.
- Verified bearing settlement `-0.2340 mm` for `W/4 = 468,043 N` and `K_V=2.0e9 N/m`.

### 3.5 Cable polygon

- For a parabolic main cable, `H ≈ wL^2/(8f)` and cable length `L_c ≈ L(1 + 8f^2/(3L^2))`.
- Compare the total hanger load plus cable self-weight with the vertical component of cable tension at the towers.

## 4. Error-to-cause table

| ANSYS message / symptom | Common cause | Fix |
|---|---|---|
| `The /BATCH command must be the first line of input` | Comment or blank line before `/BATCH` | Put `/BATCH` on line 1 |
| `There is at least 1 small equation solver pivot term` at `UX` | Disconnected or unconstrained node; wrong node numbering; all girders not tied | List elements at the node; check numbering and supports |
| Small pivot at `ROTX` | Single line of beams without torsional restraint | Add `D,node,ROTX,0` at supports or use two girders/shell |
| Small pivot at `UZ` at a top chord node | Top lateral bracing not tied to supports | Add portal diagonals/cross frames |
| Zero-frequency modes | Mechanism, disconnected node, cable without stress stiffening | Fix mechanism; add prestress pass |
| `File ...esav (needed for prestress effects) does not exist` | `ANTYPE,BUCKLE` without prior static `PSTRES,ON` | Add static prestress pass |
| `A prestressed analysis may not be performed when the previous analysis used NLGEOM,ON` | Modal `PSTRES,ON` directly after nonlinear static | Re-solve linear static with `PSTRES,ON`, then modal |
| `No dimensions set for parameter= IF` | Bare `IF` instead of `*IF` | Use `*IF,val,OP,val,THEN` |
| `Unknown parameter name= RFY` | `*GET` failed because node is not constrained or not selected | Extract reaction at the fixed node; initialise sums |
| `Node 0 of *GET command is undefined` | `*GET,...,NODE,0,...` | Use a real node number or `NODE(x,y,z)` |
| `*CFOPEN` unable to open `csv\name` | Extension placed in the directory field | Use `*CFOPEN,name,csv` |
| Duplicate rows in `*VWRITE` CSV | `*VWRITE` inside a `*DO` over array indices | Use one `*VWRITE,ARR(1),...` |
| Loop executes once in POST1 | Loop index `J` collides with internal parameter | Use `II`, `JJ`, `KK` |
| Deflection opposite to gravity | `ACEL` sign convention | With Y up, use `+g`; body force is `-rho*a` |
| Section stiffness wrong by large factor | `RECT` B/H swapped or local axis wrong | Run cantilever benchmark; `SECDATA,depth,width` for default orientation |
| Cable forces negative (compression) | Slack cable, over-supported deck, or linear tension-compression link | Check topology/supports; use tension-only/nonlinear if appropriate |
| Deflection huge at midspan of suspension bridge | Linear static without `NLGEOM,ON`; cable sag mechanism | Enable `NLGEOM,ON`, check cable area/sag |
| Model solves but reactions do not match weight | Missing/extra mass, wrong density, double-counted slab, wrong gravity sign, support reactions not all summed | Sum all reactions; check `TOTAL MASS` and `ETABLE,EVOL` |
| `A small pivot` after `NUMMRG` | Node numbers changed; old IDs reused | Merge after element creation; locate nodes by coordinates/components |
| Warning "Specified displacements ... applied only to defined and selected nodes" | `D` applied to nonexistent/unselected node | Check node selection/numbering |

## 5. Verification protocol for a new bridge model

1. **Static lint**: `apdl_guard.py` zero errors.
2. **Dry-run checks before solve**:
   - Element count, node count, section list, material list.
   - Every constrained node attached to at least one element.
   - Every bearing has the intended DOF restraints.
   - Section properties match hand values.
3. **Solve** with the actual MAPDL, capture `.out` and `.err`.
4. **Equilibrium**: sum reactions from all supports; compare with `TOTAL MASS*g + applied nodal loads`. In the grillage, the first reaction sum was wrong because the loop variable `J` executed once; `PRRSOL` exposed the error. Always cross-check the summed value with the printed reaction table.
5. **Deformation**: inspect the deformed shape (`PLDISP`) and key displacements; check sign and location.
6. **Modal**: list the first 10-20 frequencies; check for zero modes; inspect participation factors in X/Y/Z; classify modes.
7. **Sensitivity**: rerun with refined mesh or higher-order `KEYOPT(3)`; compare target quantity. For a grillage, compare with a beam formula or a shell model.
8. **Document**: record solver release, warnings/errors, key results, and limitations.

## 6. Common modelling pitfalls by category

### Geometry

- Node numbering formulas that double-count or skip a girder; check max node ID and element count.
- Coincident nodes not merged, or merged at the wrong time.
- Skew/curvature ignored.
- Section centroid offset ignored, changing effective depth.
- Bearing elevation not matching girder soffit.

### Elements

- BEAM188 with real constants instead of `SECTYPE`/`SECDATA`.
- One linear beam element per member with a moment gradient.
- SHELL181 normals inconsistent.
- LINK180 used for a member that carries bending.
- COMBIN14 with `KEYOPT(2)=0` and coincident nodes.
- MASS21 added for mass already included in density.

### Boundary conditions

- All bearings fixed longitudinally.
- Only one girder fixed and not connected to the others.
- Single-spine model without `ROTX` restraint.
- Truss top bracing without portal connection.
- Cable/hanger not attached to a deck node.
- Tower top and cable not sharing a node.
- Deck supported at too many points, making hangers slack or compressive.

### Loads

- Gravity sign reversed (`ACEL,0,-g,0` with Y up).
- Load applied before node selection or after `FDELE`.
- Units mixed between `E`, density, and geometry.
- Thermal load applied without `MP,ALPX`/`MP,REFT`.
- Prestress applied as external load without checking tendon force.
- Moving load not removed between steps.

### Analysis

- Linear static used for cable sag/suspension.
- Modal without stress stiffening for cables.
- Buckling without static prestress.
- Response spectrum used for a nonlinear isolated bridge.
- Time step too large for the highest mode or load rise time.
- Damping omitted or fitted to arbitrary frequencies.

### Postprocessing

- `SET` not updated to the correct load step/substep.
- Reaction sum incomplete.
- `*GET` from an unselected node.
- Sign conventions misread (UY negative downward; cable force sign checked against a known case).
- Reporting the first frequency as the vertical/lateral frequency without checking participation.

## 7. Reporting template

```markdown
## Model basis
- Given: ...
- Assumed: ...
- Idealisation: ...
- Excluded: ...

## Verification
- Static gate: apdl_guard.py, 0 errors, N warnings (reviewed)
- Solver: ANSYS 18.0, 0 errors, 0 warnings, job ...
- Equilibrium: sum reactions = ... N; weight + loads = ... N; difference ...
- Key results: ...
- Sensitivity: ...

## Limitations and next steps
- ...
```
