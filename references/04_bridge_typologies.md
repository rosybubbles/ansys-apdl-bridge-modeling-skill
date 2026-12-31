# 04. Bridge typologies: modelling recipes

Each recipe lists the structural system, a defensible idealisation, the node/element recipe, supports, checks, and failure modes. The templates in `assets/templates/` implement the first six global families in executable APDL.

## 1. Beam, slab, and girder bridges

### 1.1 Simply supported multi-girder bridge

**System**: deck slab on precast T-girders, box girders, or steel I-girders, with end diaphragms and bearings at each girder.

**Idealisation**: grillage of longitudinal `BEAM188` girders at spacing `S_G`, with an effective top flange representing the slab; transverse `BEAM188` diaphragms at supports and midspan. Use `KEYOPT(3)=3` cubic or at least 8 elements per span.

**Recipe** (verified in `01_simply_supported_grillage.inp`):

- Nodes: `NG*(NSEG+1)` at `x = i*L/NSEG`, `y = 0`, `z = Z0 + (j-1)*S_G`, `Z0 = -0.5*(NG-1)*S_G`.
- Girders: connect adjacent nodes along each girder; section I with bottom flange, top effective slab flange, depth, web.
- Diaphragms: connect girder nodes across `z` at stations `0, NSEG/2, NSEG`; section RECT with depth as `B`, width as `H`.
- Bearings: all girder end nodes restrain `UY` and `UZ`; only one node restrains `UX` for a simply supported bridge. Restraining all girders in `UX` creates a fixed-fixed plan condition and prevents thermal movement.
- Load: `ACEL,0,+g,0` for self-weight; add traffic as nodal/line loads at the deck level or as equivalent girder loads.
- Checks: reaction sum equals `volume*density*g + added load`; midspan deflection positive downward; first vertical frequency compared with a beam estimate.

**Failure modes**:

- Only one end restrained in `UZ`, allowing plan rotation about Y.
- Every girder fixed longitudinally.
- Top flange width not tied to the tributary deck width.
- Diaphragm `RECT` dimensions swapped, making the diaphragm weak out of plane.

### 1.2 Continuous girder bridge

**System**: two or more spans continuous over piers, often with variable depth or haunched sections near piers.

**Idealisation**: grillage or single spine for global behaviour; shell model for box-girder shear lag and diaphragm forces. For a variable-depth girder, define a `SECTYPE,,TAPER` or multiple section IDs assigned to element groups; do not approximate a haunch with a single average depth if the target is deflection or negative moment near piers.

**Supports**: one fixed bearing per pier line or one fixed pier; other bearings slide longitudinally. Vertical and transverse restraints at every bearing. If the bridge is monolithic with the piers, model the pier-column stiffness explicitly; a rigid support at the pier top overestimates continuity stiffness.

**Checks**:

- Negative support moments and positive span moments have the expected sign and approximate `wL^2` magnitudes.
- Thermal expansion produces movement at sliding bearings and restraint forces only at the fixed pier.
- For a box shell, compare longitudinal bending stress at midspan with a beam estimate and check transverse cantilever moment.

**Failure modes**:

- Every pier fixed in `UX`, suppressing thermal movement.
- Diaphragm omitted at supports, causing web distortion and local bearing stress errors.
- Haunch not represented, underestimating negative moment capacity but overestimating deflection.

### 1.3 Slab and voided slab bridges

**System**: reinforced concrete slab or voided slab on abutments/piers, possibly skewed or curved.

**Idealisation**: `SHELL181`/`SHELL281` with solid or equivalent orthotropic stiffness for voids, or a grillage of beam strips calibrated to a shell model. For a voided slab, a shell with reduced thickness or an equivalent orthotropic plate can capture global behaviour; local wheel load needs a solid/shell submodel around the void.

**Supports**: line bearings or elastomeric bearings; for a skewed slab, bearing directions may be normal/tangential to the abutment. Use local coordinate systems for skew supports.

**Failure modes**:

- Modelling a voided slab as a solid slab, overestimating mass and stiffness.
- Skew angle ignored, producing unconservative corner reactions.
- Missing torsional restraint at bearings.

## 2. Composite steel-concrete girder bridges

**System**: steel I-girders or box girders with a concrete deck, shear studs, and cross frames.

**Idealisation options**:

1. **Grillage with transformed section**: steel girder plus an effective slab flange. Use `E_slab/E_steel` modular ratio to transform slab area if mixing materials in a single section; or use `SECTYPE,,BEAM,MESH`/built-up section with multiple materials if the release supports it.
2. **Beam + shell**: steel girder `BEAM188` and concrete slab `SHELL181`, connected by rigid links or `CERIG` for full composite action. For partial composite action, use discrete `COMBIN14`/`LINK180` shear connectors with a calibrated slip stiffness.
3. **Shell/solid submodel**: for studs, web breathing, and local buckling, use a detailed submodel driven by global displacements.

**Critical details**:

- Do not count the slab in both the beam flange and a separate shell. Choose one load path.
- For full composite action with rigid links, `CERIG` is limited to small deflection; for large rotation use `MPC184` rigid links.
- The slab effective width depends on span, spacing, and edge distance; record the code clause used.
- Cross frames/diaphragms control lateral-torsional buckling and load distribution; omitting them changes both modes and girder forces.
- For staged construction (steel girder erected before slab hardens), use element birth/death or separate load steps with the slab stiffness activated after the wet concrete load.

**Failure modes**:

- Double-counted slab stiffness/mass.
- Rigid links at every node creating an unrealistically stiff composite action without checking stud capacity.
- No cross frames, leading to lateral-torsional modes.

## 3. Box-girder bridges

**System**: single-cell or multi-cell box girders, cast-in-place or precast, with cantilever wings, webs, bottom slab, and diaphragms.

**Idealisation**:

- Global bending: single spine beam with section properties; add rigid links to the deck if the beam node line is not at the centroid.
- Distortion, shear lag, cantilever slab, and diaphragm forces: shell model with `SHELL181`/`SHELL281`.
- Local bearing/anchorage: solid submodel.

**Shell recipe** (verified in `02_continuous_box_girder_shell.inp`):

- Six nodes per station: top-left tip, top-left web, top-right web, top-right tip, bottom-left web, bottom-right web.
- Six shell elements per segment: left cantilever, central top slab, right cantilever, left web, right web, bottom slab. Assign thickness sections: top, web, bottom, diaphragm.
- Orient normals consistently outward.
- Add end diaphragms at abutments and pier diaphragms at supports for load transfer. For a three-span bridge, supports at stations `1, 1+NSEG, 1+2*NSEG, 1+3*NSEG`.
- Bearings under the bottom web nodes; one pier line fixed in `UX`, other bearings sliding longitudinally but restrained in `UZ`.

**Checks**:

- Support reactions sum to the total weight.
- Midspan deflection is small for a stiff box; in the verified 30+36+30 m model, midspan deflection was `-3.40 mm` and the first three frequencies were 5.76, 8.02, and 9.54 Hz.
- Cantilever tip deflection and transverse slab moment are sensitive to the number of elements across the cantilever.

**Failure modes**:

- Webs and slabs not connected at shared nodes (duplicate coincident nodes without merge).
- Inconsistent shell normals, flipping pressure or top/bottom stress.
- Only one shell element across the cantilever, missing the cantilever moment gradient.
- Diaphragms omitted, overestimating distortion and underestimating local web forces.

## 4. Truss bridges

**System**: through-truss, deck-truss, Warren/Pratt/Howe trusses, with top/bottom chords, verticals, diagonals, lateral bracing, and portal frames.

**Idealisation**: pin-jointed `LINK180` members for global axial forces; `BEAM188` for gusset-connected members where bending continuity matters; shell/solid submodel for gusset plates and member buckling.

**Recipe** (verified in `06_truss_bridge.inp`):

- Two truss planes at `z = ±Z_TRUSS`; bottom chord nodes at every panel point; top chord nodes at interior panel points.
- Chords, verticals, diagonals, and end diagonals as LINK180 with area real constants.
- Bottom lateral struts and X-bracing; top lateral struts and X-bracing.
- **End portal diagonals** connecting top chord nodes to bottom chord nodes at the end panels. Without them, the top lateral system is a mechanism in `UZ` even with top X-bracing. This was verified by a singular-pivot failure before the portal diagonals were added.
- Supports: one pin at one corner, rollers/transverse restraints at the other three corners. Avoid over-constraining more bearings than the truss system needs; check reactions for unintended uplift or negative values.
- Load: self-weight plus a patch load at bottom chord nodes. In the verified 80 m truss, a 1 MN midspan patch produced `-82.6 mm` at midspan, and the total reaction matched member weight plus 1 MN.

**Checks**:

- All members in tension/compression as expected for the truss type; no zero-force mechanism.
- Modal solve has no zero-frequency modes; the first modes should be lateral/torsional or vertical depending on bracing.
- Member buckling: LINK180 does not capture member buckling; check Euler loads or add imperfection/beam models separately.

**Failure modes**:

- Missing portal bracing or top lateral system.
- Accidental moment continuity at joints when the design assumes pins (or vice versa).
- Loads applied at mid-member without a node.

## 5. Arch bridges

**System**: deck arch, half-through arch, through arch (tied arch), with arch ribs, spandrel columns/hangers, deck, and bracing.

**Idealisation**: two-rib `BEAM188` arch with spandrel columns and a grillage deck for deck arches; tied arch with `LINK180` tie and hangers; shell/solid for rib local stability and anchorage.

**Recipe** (verified in `04_arch_bridge.inp`):

- Parabolic arch `y(x) = -f + 4 f (x/L)(1 - x/L)` for springings at `y=-f` and crown at `y=0`.
- Two ribs at `z = ±Z_RIB`; deck edge girders at the same `z`; cross beams at every station.
- Arch rib `RECT` with B as in-plane depth and H as out-of-plane width (local y is in the arch plane under default orientation).
- Spandrel columns at interior stations except the crown; merge arch crown nodes with deck nodes after element creation with `NUMMRG,NODE`. Do not call `NUMCMP,NODE` before creating elements that use old node numbers.
- Pinned arch springings: `D,node,ALL,0` at the four springing nodes. Deck end bearings restrain `UY` and `UZ`; one end restrains `UX`.
- In the verified 100 m span, 20 m rise arch, crown deflection was `-2.23 mm`, quarter-point `-9.54 mm`, and reactions matched the total weight.

**Checks**:

- Horizontal thrust at springings is present and balanced by the arch compression.
- Crown and quarter-point deflections are consistent with arch action.
- For steel arches, check in-plane and out-of-plane buckling with a beam model and `ANTYPE,BUCKLE`; for concrete arches, check cracking and thrust.
- For tied arches, the tie must be tension-only or pre-tensioned; a linear link tie can take compression unrealistically.

**Failure modes**:

- Spandrel columns not connected at the crown or merged before element creation.
- Arch springings modelled as rollers, removing horizontal thrust.
- Out-of-plane bracing omitted, giving zero or very low lateral modes.
- Rib section axes swapped, making the rib bend about the weak axis.

## 6. Cable-stayed bridges

**System**: deck, one or two pylons/towers, stay cables in one or two planes, bearings, anchorages.

**Idealisation**:

- **Single-spine**: one `BEAM188` deck, one pylon, cables as `LINK180`. Suitable for vertical static and preliminary cable-force studies. It cannot capture torsion or wind flutter.
- **Twin-girder or shell**: two edge girders + cross beams or a shell deck, two cable planes. Use for lateral/torsional modes, wind, and cable-deck interaction.
- **Tower/deck connection**: monolithic (shared node) or bearings with vertical/transverse restraints. The verified template uses a monolithic single-pylon joint and states this limitation.

**Recipe** (verified in `03_cable_stayed_bridge.inp`):

- Deck nodes at 10 m stations; pylon nodes at base, deck joint, and four cable anchor elevations.
- Fan arrangement: 4 cables per side, anchored at increasing heights (38, 47, 56, 65 m in the template) to deck points at 20, 40, 60, 80 m from the pylon.
- Cables as `LINK180` with area `R,10,A_C`; deck and pylon as `BEAM188` with sections.
- Pylon base fixed; abutment bearings restrain `UY` and `UZ`; one end restrains `UX`.
- Static: self-weight. In the verified 200 m deck, 65 m pylon model, deck deflection at 50 m from the pylon was `-53.6 mm`, pylon top movement `-0.94 mm`, and all 8 cables were in tension (317-800 kN).
- Modal: 20 modes ranged from 0.107 to 1.634 Hz. The lateral-dominant mode was 0.422 Hz with 99.98% Z effective mass. The low modes are lateral/torsional/local; vertical modes occur higher. Do not report the first frequency as "the vertical frequency" without checking participation.

**Cable force and sag**:

- For preliminary analysis, cable sag can be approximated with an Ernst equivalent modulus. For final analysis, model the cable as multiple links with `NLGEOM,ON` and initial prestress.
- Cable forces should be checked for tension under dead + live load; compression means slackening and a nonlinear reanalysis.
- Cable pretension can be introduced by initial strain (`INISTATE` on LINK180), equivalent thermal cooling, or the `PRETS179` pretension element. Each method has different post-processing; document which is used.

**Failure modes**:

- Single-spine model used for torsion/wind.
- Cables connected to deck at nodes that do not exist (mid-element anchors).
- Pylon base pinned instead of fixed, or deck not connected to pylon.
- Cables modelled as beams with unrealistic bending stiffness.

## 7. Suspension bridges

**System**: main cables over towers, hangers, stiffening deck, side spans, anchorages, towers, and often central cable bands.

**Idealisation**: two main cable planes as `LINK180` polylines, vertical hangers as `LINK180`, deck as two edge girders + cross beams (`BEAM188`), towers as `BEAM188` portal frames. For wind/ flutter and cable local modes, use a shell deck and more cable elements.

**Recipe** (verified in `05_suspension_bridge.inp`):

- Stations every 10 m from anchorage to anchorage; main span parabolic cable `y = (Y_TOWER - f) + f*(x/100)^2`; side spans straight from tower top to anchorage.
- Main cables and hangers as LINK180 with separate real constant sets (ANSYS 18.0 syntax).
- Towers: two legs per tower, cross beams at mid-height and top; tower top nodes shared with the main cables.
- Deck supported vertically and transversely at the towers only; anchorages fixed; tower bases fixed. Do not add vertical deck supports at the anchorages if side-span hangers are meant to carry the deck, or check that hanger forces remain tensile.
- Static: `NLGEOM,ON` is required. The verified model gave midspan deflection `-0.731 m` (about L/274), quarter-point `-0.395 m`, tower-top movement `0.092 m`, and total reactions matching mass.
- Modal: a prestressed modal solve cannot directly follow `NLGEOM,ON` in ANSYS 18.0. The verified template does a second linear static solve with `NLGEOM,OFF` and `PSTRES,ON`, then modal with `PSTRES,ON`. The first three frequencies were 0.173, 0.228, and 0.231 Hz.

**Checks**:

- Hanger forces are tensile; any negative hanger force indicates a slack hanger or an over-supported deck.
- Main cable tension is consistent with `H ≈ wL^2/(8f)`.
- Tower-top movement under cable pull is plausible; if excessive, check tower stiffness and cable pretension.
- Modal frequencies are low for long flexible spans; identify lateral, vertical, and torsional modes separately.

**Failure modes**:

- Linear static without `NLGEOM,ON`: metre-level sag or mechanism-like behavior.
- Zero-frequency cable modes in modal analysis without prestress/stress stiffening.
- Hangers modelled as beams or with bending stiffness.
- Tower and cable not sharing a node, or cable passing through the tower without a saddle connection.

## 8. Rigid-frame bridges

**System**: deck monolithically connected to piers/abutments; portal frames; multi-span frames.

**Idealisation**: `BEAM188` frame with explicit pier columns and deck; shell model for joint regions. Column bases fixed or elastic (soil springs); deck-column joints rigid (shared node or `MPC184`/`CERIG` for small deflection).

**Checks**:

- Frame action produces moment transfer between deck and columns; compare with a frame hand solution.
- Thermal expansion is restrained by the monolithic connections; include temperature loads and check column forces.
- For skewed frames, use local coordinates and check biaxial bending.

**Failure modes**:

- Pinned column bases or hinges at deck-column joints when the design is monolithic.
- Column stiffness ignored (rigid supports), overestimating deck continuity.
- No thermal load, missing the main design action for rigid frames.

## 9. Curved and skew bridges

**System**: horizontally curved girders, skewed abutments/piers, curved box girders, ramps.

**Idealisation**:

- Curved girders: model the actual curved alignment with short straight beam segments (at least 8-12 per span; 4-6 degree per segment) and radial diaphragms. For curved box girders, shell model to capture torsion and distortion.
- Skew: define support lines and bearings in local coordinates; do not approximate a 30-45 degree skew with an orthogonal support line.
- Coupled bending-torsion: a curved girder under vertical load develops torsion; a single spine with only vertical bending stiffness will miss it. Use a grillage with cross frames or a shell model.

**Checks**:

- Support reactions are unequal; inner bearings may uplift under certain load cases.
- Torsional moment in girders is non-zero and balanced by bearings/cross frames.
- Modal modes show coupled lateral-torsional behaviour.

**Failure modes**:

- Straight beam approximation for a strongly curved bridge.
- Bearings all radial or all tangential without checking restraint directions.
- Diaphragms not radial, causing distortion.

## 10. Railway and high-speed railway bridges

**System**: simply supported or continuous box girders, long-span cable-stayed/arch bridges, with track, ballast, fasteners, and trains.

**Idealisation**:

- Global: grillage or shell box girder; train as moving point/axle loads (`F` at successive nodes/time steps) or a mass-spring vehicle model for vehicle-bridge interaction.
- Track/ballast: add mass and stiffness (distributed load or spring layer); do not ignore ballast mass for dynamic response.
- High-speed effects: resonance, damping, and track irregularity matter; use transient analysis with a validated time step and damping.

**Checks**:

- Deflection limits and vertical acceleration at deck; first vertical frequency compared with train excitation frequencies.
- Bearing forces and uplift under eccentric train loading.
- For long-span railway bridges, wind and train-wind interaction may govern; structural APDL alone is not enough.

**Failure modes**:

- Train load applied as a static equivalent for a dynamic resonance question.
- Ballast/track mass omitted, overestimating frequencies.
- Damping not specified or set unrealistically.

## 11. Pedestrian and long-span bridges

- **Pedestrian bridges**: lightweight, frequency-sensitive, susceptible to walking/human-induced vibration. Model mass and damping carefully; check lateral and vertical modes in the 1-5 Hz range; use harmonic or transient pedestrian load models.
- **Long-span bridges**: wind stability, flutter, buffeting, cable sag, geometric nonlinearity, and construction stages govern. APDL structural models provide stiffness/mass/damping; aerodynamic forces and flutter derivatives need a validated wind model or coupled analysis. Do not claim flutter verification from a structural modal model alone.

## 12. Temporary and staged structures

- Construction stages: element birth/death (`EKILL`/`EALIVE`), activation of stiffness/mass by load step, pretension of cables, closure joints, and creep/shrinkage of concrete.
- For cable-stayed bridges, stage-by-stage cable tensioning and deck closure determine the final dead-load state; a one-step model is not equivalent.
- Verify stage results against design camber and cable forces; check that killed elements do not carry load and that newly activated elements start stress-free.

## 13. Typology selection summary

| Feature | Grillage | Shell box | Beam+link cable | Beam arch | Truss |
|---|---|---|---|---|---|
| Global bending | Yes | Yes | Yes | Yes | Yes (axial) |
| Load distribution between girders | Yes | Limited | No (single spine) | No | N/A |
| Distortion / shear lag | No | Yes | No | No | No |
| Torsion of curved box | No | Yes | No | No | No |
| Cable sag / slackening | No | No | Yes (nonlinear) | Ties yes | N/A |
| Local stress / fatigue | No | Partly | No | No | No |
| Typical verified use | 30-40 m girder bridges | 30-60 m box spans | 100-300 m cable bridges | 60-200 m arch | 50-120 m truss |
