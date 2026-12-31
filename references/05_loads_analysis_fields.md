# 05. Loads, analysis fields, and solution strategies

## 1. Load-case discipline

A bridge model is a set of load cases and combinations, not a single load. At minimum define:

| Load case | APDL implementation | Notes |
|---|---|---|
| Self-weight | `ACEL,0,+g,0` with `MP,DENS` | Y up; body force = `-rho*a`; verified sign |
| Superimposed dead load | `F` nodal loads, `SFBEAM` line loads, or shell pressure | Include barriers, wearing surface, ballast, utilities |
| Live/traffic load | Influence-surface loads, moving load steps, or vehicle model | Lane factors, dynamic allowance, eccentricity |
| Prestress | Initial strain, pretension element, or equivalent load | Separate from external loads; check immediate/effective |
| Thermal | `TUNIF`, `BF,TEMP`, or `LDREAD,TEMP` from thermal model | Include uniform and gradient components |
| Seismic | Response spectrum or time history | Multi-support excitation if supports differ |
| Wind | Pressure time history on `SURF154` or shell faces | Requires validated aerodynamic coefficients |
| Construction | Element birth/death, stage loads, cable pretension | Final state depends on path |
| Accidental/contact | Nonlinear static/transient with `NLGEOM,ON` | Bearing uplift, collision, cable slackening |

Use separate load steps or load cases so that each can be checked and combined. In ANSYS 18.0, `FDELE,ALL,ALL` removes nodal loads before the next step; `DDELE` removes constraints; `SFLDELE` removes surface loads. Always inspect the load step table (`LSLIST` or the solver output) before trusting a multi-step run.

## 2. Static analysis

```apdl
/SOLU
ANTYPE,STATIC
ACEL,0,9.81,0
SOLVE
FINISH
```

- Linear static is valid for small deflections, linear materials, and no contact/slackening.
- `NLGEOM,ON` activates large deflection and stress stiffening. Use it for cable structures, suspension bridges, thin arches, and any mechanism-like system.
- `NSUBST,20,100,10` and `AUTOTS,ON` are a reasonable starting point for a nonlinear bridge static step; adjust after checking convergence.
- For a nonlinear static run, inspect the convergence monitor and the final time. A run that stops at a fraction of the load is not a converged result.
- For load stepping, `TIME` sets the load-step time; `KBC,0` ramps loads, `KBC,1` applies stepped loads.

## 3. Modal analysis

```apdl
/SOLU
ANTYPE,MODAL
MODOPT,LANB,10
MXPAND,10,,,YES
SOLVE
FINISH
```

- Request enough modes to cover the directions and frequency range of interest. For a bridge, the first lateral, vertical, and torsional modes may occur in different frequency bands; do not report only the first mode.
- Check modal participation factors and effective mass. In the cable-stayed template, several low modes had near-zero translational participation; the lateral-dominant mode was mode 5 at 0.422 Hz. Reporting "first frequency = 0.107 Hz" as the lateral frequency would have been wrong.
- Prestressed modal: include stress stiffening from cable/prestress forces with `PSTRES,ON`. In ANSYS 18.0, a prestressed modal solve directly after `NLGEOM,ON` is rejected; use a separate linear static pass with `PSTRES,ON`, then modal with `PSTRES,ON`. This is implemented in `05_suspension_bridge.inp`.
- Damping: modal damping can be specified with `DMPRAT` or element/material damping; for response-spectrum or time-history work, define damping explicitly and consistently.
- Spurious zero modes usually mean a mechanism: missing torsional restraint, missing lateral bracing, disconnected nodes, or cables without stress stiffening. Fix the model; do not ignore zero modes.

## 4. Eigen-buckling

```apdl
/SOLU
ANTYPE,STATIC
PSTRES,ON
F,NTOP,FY,-P_REF
SOLVE
FINISH

/SOLU
ANTYPE,BUCKLE
BUCOPT,LANB,3
MXPAND,3,,,YES
SOLVE
FINISH

/POST1
SET,1,1
*GET,BUCK1,MODE,1,FREQ
```

- ANSYS 18.0 requires the static prestress pass to produce the `.esav` file. Without it, the buckling solve fails with "File ...esav (needed for prestress effects) does not exist."
- The buckling load factor multiplies the reference load. In the verified 30 m cantilever pier, `BUCK1 = 16.3288` for a 1 MN reference load, versus the Euler value `pi^2 EI/(4H^2) = 16.34`; the square section gives a repeated mode with the same factor.
- Linear eigen-buckling gives an upper-bound elastic critical load for a perfect structure. It does not capture imperfections, residual stress, plasticity, or post-buckling. For design, follow with nonlinear buckling with an imperfection or a code check.
- For arch and cable-stayed bridge global stability, include geometric stiffness from dead load and cable forces; for local member buckling, use beam/plate models with effective lengths.

## 5. Harmonic response

Use for steady-state resonance, machine excitation, or harmonic pedestrian/wind loads approximated by sinusoids.

- Set `ANTYPE,HARMIC`; select the solution method (full or mode-superposition), define frequency range and number of points (`HARFRQ`, `NSUBST`), and damping.
- Apply loads as amplitudes with the correct phase; use complex loads or table loads where phase lag matters.
- Check that the frequency step resolves the peak: refine near resonance.
- A harmonic analysis is linear around the prestressed state; for cable slackening or contact, use transient nonlinear analysis instead.

## 6. Response-spectrum analysis

Use for seismic design when a code spectrum is available and the structure remains essentially linear.

Workflow:

1. Modal analysis with enough modes to capture at least 90% of effective mass in each principal direction (or the code-required percentage).
2. Define the response spectrum (period/frequency vs spectral acceleration/displacement) for the site, damping, and direction.
3. Run the spectrum analysis, combine modes (SRSS or CQC as appropriate), and combine orthogonal directions per the governing code.
4. Recover member forces and displacements, and check signs/combinations.

APDL commands for spectrum definition and mode combination are release- and code-specific (`ANTYPE,SPECTR`, spectrum data commands, and combination commands). Confirm the exact sequence in the Structural Analysis Guide for your release before writing the macro. Do not paste a spectrum command block from an unverified source.

For bridges with isolation, friction bearings, or significant nonlinearity, response-spectrum analysis is not sufficient; use nonlinear time-history analysis.

## 7. Transient and time-history analysis

```apdl
/SOLU
ANTYPE,TRANSIENT
TRNOPT,FULL
NLGEOM,ON
TIMINT,ON
AUTOTS,ON
DELTIM,0.01,0.001,0.05
OUTRES,ALL,ALL
TIME,10.0
SOLVE
FINISH
```

- Use `TRNOPT,FULL` for nonlinear or multi-support excitation; mode superposition is only valid for linear systems.
- Time step: resolve the highest mode of interest (typically 10-20 points per period) and the load rise time. Run a time-step sensitivity check.
- Damping: Rayleigh damping (`ALPHAD`, `BETAD`), material damping, or modal damping; document the target damping ratio and the two frequencies used to fit Rayleigh coefficients.
- Ground motion: uniform base excitation can be applied with `ACEL` table loads; multi-support excitation uses displacement/acceleration tables at supports (`D` or `ACEL` with tables). Ensure consistent sign and units.
- Table loads: define a `TABLE` array with time in row 0 and force/acceleration in column 1, then reference it with `%TAB%` in `F` or `ACEL`. Check the table interpolation (`KBC` and table type).
- For vehicle-bridge interaction, a moving force model is a sequence of load steps or a transient table; a full vehicle-bridge model uses mass-spring-damper vehicle elements coupled to the deck via contact or rigid links. Start with a moving-force model and validate against an influence-line solution before adding vehicle dynamics.

## 8. Moving loads and influence lines

Two verified approaches:

1. **Load-step influence line** (`09_moving_load_influence.inp`): loop over load positions, `FDELE,ALL,ALL`, apply a unit nodal load, `SOLVE`, then in POST1 select each load step (`SET,II,1`) and extract midspan deflection and reaction. For a 20 m simply supported beam, the peak midspan deflection was `-0.04673 m` under 1 MN versus the Euler-Bernoulli value `-0.04650 m` (0.49% difference, consistent with shear deformation and discretisation).
2. **Transient moving load**: define force-time tables for each axle and run a transient analysis. This is needed for dynamic amplification, resonance, and high-speed railway bridges.

For a real bridge:

- Place load positions at nodes; if the influence line needs a finer resolution, add nodes or use interpolation.
- Apply lane factors and multiple lanes with eccentricity; do not use a single centreline load for eccentric bearing checks.
- For moving loads on cable-stayed or suspension bridges, nonlinear geometry and cable slackening may matter at high load levels; check whether a linear influence line is admissible.

## 9. Thermal analysis

- **Uniform temperature**: `TUNIF,value` or `BF,ALL,TEMP,value`; define `MP,ALPX` and `MP,REFT` for each material.
- **Temperature gradient**: apply nodal temperatures through the depth (solid) or layered/section temperatures (shell/beam). For a shell, the temperature input across layers/section points is element-specific; check the SHELL181/SHELL281 Element Reference. For a beam, a temperature gradient can be applied through section points; verify the command fields in the Element Reference.
- **Thermal stress**: a static structural analysis with temperature body loads and structural constraints. If the temperature field comes from a thermal analysis, read it with `LDREAD,TEMP` from the thermal result file.
- **Bridge-specific**: include uniform temperature change, top-to-bottom gradient (e.g. solar heating), and bearing movement. Restraining all bearings longitudinally produces large fictitious thermal forces; model sliding bearings correctly.
- **Verification**: a free bar under uniform temperature should expand without stress; a fully restrained bar should develop `sigma = -E*alpha*dT`. Run this simple check before the bridge thermal model.

## 10. Prestress

Methods, in increasing fidelity:

1. **Equivalent loads**: apply prestress as end moments/axial forces or equivalent nodal loads. Fast, but cannot capture tendon profile effects or losses.
2. **Initial strain on tendon links**: model tendons as `LINK180` and assign an initial elastic strain with `INISTATE` (the ANSYS verification manual VM53 uses this approach for a tensioned string). Check the exact `INISTATE` sequence for your release and verify the resulting tendon force equals `E*A*epsilon`.
3. **`PRETS179` pretension element**: define a pretension section on the tendon mesh (`PSMESH`) and apply a pretension load. This is the standard APDL approach for bolts and tendons; the post-processing gives the pretension force and adjustments.
4. **Equivalent thermal cooling**: give the tendon a negative temperature change with a high `ALPX` so that it shortens and compresses the concrete. This is a common approximation, but it couples the tendon to thermal loads and must be documented.

For a prestressed concrete girder:

- Check immediate prestress transfer, long-term losses (elastic shortening, creep, shrinkage, relaxation, friction, anchorage set), and service load stresses.
- Creep and shrinkage require material models and a time-stepped analysis; do not claim long-term losses from a single elastic step.
- Prestress plus staged construction is path-dependent; use element birth/death and stage-specific boundary conditions.

## 11. Staged construction

- Use `EKILL` to deactivate elements not yet built and `EALIVE` to reactivate them. Killed elements have negligible stiffness but retain mass unless mass is also controlled; verify the treatment of mass in your release.
- Apply stage loads at the stage they occur: wet concrete, formwork, construction equipment, cable tensioning, closure pours.
- For cable-stayed bridges, stage-by-stage tensioning determines the final cable forces; a one-step dead-load model is not a substitute.
- For composite bridges, activate the slab after the steel girder has deflected under wet concrete; this changes the final stress distribution.
- Check that each stage converges and that reactions are equilibrium-consistent. A stage that relies on a temporary support removed later must have that support deactivated at the right step.

## 12. Soil-structure interaction and foundations

- **Discrete springs**: `COMBIN14` for translational/rotational soil stiffness, `COMBIN39` for nonlinear p-y/t-z curves. Calibrate stiffness from geotechnical data; do not invent values.
- **Pile models**: `BEAM188` piles embedded in soil springs, or `LINK180` truss piles for a simplified pile group; pile cap as `SHELL181`/`SOLID186`.
- **Continuum soil**: `SOLID185`/`SOLID186` with appropriate extent and boundary conditions (viscous absorbing boundaries or free-field columns for seismic SSI).
- **Boundary extent**: continuum soil models need a domain large enough that boundary reflections do not dominate; run a mesh/extent sensitivity check.
- **Seismic SSI**: use time-history analysis with multi-support input or a free-field column; response-spectrum analysis with fixed bases ignores SSI.

## 13. Wind and aerodynamic effects

APDL structural models can receive wind pressure time histories and compute buffeting/transient response. They do not, by themselves, compute aeroelastic flutter derivatives.

- Apply pressure to shell/solid faces with `SURF154` or surface loads. Map the pressure from a CFD or wind-tunnel database; do not invent pressure coefficients.
- For buffeting, use a transient analysis with a validated turbulence field and aerodynamic admittance.
- For flutter, a coupled aeroelastic analysis or a validated flutter-derivative model is required. A structural modal model with low torsional frequency is not flutter verification.
- For bridge decks, include aerodynamic shape and damping; a single-spine model cannot capture torsional flutter.

## 14. Fatigue and durability

- Global beam/shell models give nominal stress ranges at hotspots if the detail is modelled at the right scale. For welded details, use a local shell/solid submodel with a mesh that resolves the hotspot stress, or a structural hot-spot stress approach.
- Extract stress histories from the transient analysis, perform rainflow counting, and apply the appropriate S-N curve and damage accumulation.
- APDL has fatigue post-processing capabilities; the exact command sequence is release-specific. Confirm in the Fatigue Analysis Guide before scripting.
- Do not claim fatigue life from a single static stress or from a global beam model without a detail-specific S-N curve and stress-range check.

## 15. Model updating and optimization

- **Model updating**: compare modal frequencies/mode shapes or static deflections with measurements; adjust identified parameters (bearing stiffness, concrete modulus, deck mass, composite action) within physical bounds. Use sensitivity analysis to select parameters; do not fit dozens of parameters to a few frequencies.
- **Optimization**: APDL can be driven by external optimizers or ANSYS design optimization tools. Define design variables with physical bounds, state variables (stress, deflection, frequency), and an objective (mass, cost, cable force variance). Verify the optimum with a full nonlinear run and check that constraints are not active due to a modelling artifact.
- **Cable force optimization**: for cable-stayed bridges, target a desired deck profile or bending moment under dead load. Use influence matrices or iterative cable tuning, then verify with a staged construction analysis.

## 16. Nonlinear and contact analysis

- Nonlinear sources: material plasticity, concrete cracking, contact, large deflection, cable slackening, bearing uplift, soil nonlinearity.
- Use `NLGEOM,ON`, appropriate `NSUBST`/`AUTOTS`, and `NROPT` settings. Monitor convergence; cut back the step if needed.
- Contact requires a calibrated normal stiffness and penetration tolerance; too stiff causes convergence problems, too soft gives penetration. Check contact status and penetration.
- For bearing uplift/sliding, a `COMBIN39` gap spring or `CONTA174` contact pair is more realistic than a linear spring in tension. Validate the simplified model against the contact model before using it for many load cases.

## 17. Field-selection summary

| Question | Analysis | Key APDL | Mandatory check |
|---|---|---|---|
| Static girder forces | Static, linear/nonlinear | `ANTYPE,STATIC`, `ACEL`, `F`, `SFBEAM` | Reaction sum, deflection shape |
| Natural frequencies | Modal | `ANTYPE,MODAL`, `MODOPT,LANB`, `MXPAND` | No zero modes, participation |
| Cable/prestress modes | Prestressed modal | Linear static `PSTRES,ON`, then modal `PSTRES,ON` | Stress stiffness present |
| Buckling | Eigen-buckling | Static `PSTRES,ON`, then `ANTYPE,BUCKLE`, `BUCOPT` | Euler benchmark, mode shape |
| Moving load | Load steps or transient | `FDELE`, `F`, `SOLVE`, `SET,ii,1`; or tables | Influence line analytic check |
| Earthquake | Response spectrum or transient | `ANTYPE,SPECTR` or `ANTYPE,TRANSIENT` | Mass participation, damping |
| Thermal | Static with temperature | `TUNIF`/`BF,TEMP`, `MP,ALPX`, `MP,REFT` | Free/restrained bar check |
| Wind buffeting | Transient | `SURF154` + pressure tables | Pressure mapping, damping |
| Construction | Staged static | `EKILL`/`EALIVE`, stage loads | Stage equilibrium, camber |
| Soil-structure | Static/modal/transient with springs/continuum | `COMBIN14`/`COMBIN39`, `SOLID` | Spring calibration, boundary extent |
