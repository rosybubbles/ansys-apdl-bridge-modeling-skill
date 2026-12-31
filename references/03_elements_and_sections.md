# 03. Elements, sections, materials, and mesh

## 1. Element selection matrix

| Element | Type | DOF per node | Use in bridge models | Avoid when |
|---|---|---|---|---|
| `BEAM188` | 3D 2-node Timoshenko beam | 6 (7 with warping) | Girders, grillage, towers, arch ribs, piers, deck spine, cross beams | Local flange/web stress, shear lag, fatigue hot spots |
| `BEAM189` | 3D 3-node quadratic beam | 6 (7 with warping) | Curved members, tapered sections, higher-order bending | Simple straight members where BEAM188 cubic is enough |
| `SHELL181` | 4-node shell | 6 (or 3 membrane) | Box-girder slabs/webs, composite deck, diaphragms, steel plates | Through-thickness stress, solid bearing zones |
| `SHELL281` | 8-node quadratic shell | 6 | Curved shells, higher accuracy, distortion | Coarse models where linear shells suffice |
| `SOLID185` | 8-node solid | 3 | Bearing blocks, anchorage zones, pile caps, local contact | Whole bridge global models |
| `SOLID186` | 20-node quadratic solid | 3 | Local stress, contact, fatigue details | Large models without submodeling |
| `SOLID187` | 10-node tet | 3 | Complex local geometry | Thin walls, bending-dominated parts without enough elements |
| `LINK180` | 3D spar / truss / cable | 3 | Truss members, main cables, hangers, tie rods, tendons | Members carrying bending or compression buckling without imperfections |
| `COMBIN14` | Spring-damper | 3 or selected single DOF | Elastomeric bearings, soil springs, discrete supports | Friction, uplift, nonlinear gap |
| `COMBIN39` | Nonlinear spring | 3 (selected DOF) | Bearing uplift, gap, nonlinear soil, cable slackness | Simple linear bearings |
| `COMBIN40` | Spring-slider-damper | 3 | Friction/sliding isolation, gap elements | Large-slip contact with 3D surfaces |
| `MASS21` | Point mass | 3 or 6 | Lumped mass, ballast, vehicle mass, deck mass correction | Distributed mass that beams/shells already capture |
| `SURF154` | Surface effect | 3 | Wind pressure, fluid pressure, surface loads on solids | Loads that should be consistent nodal loads on shells |
| `TARGE170`/`CONTA174` | Target/contact pair | 3 | Bearing contact, deck joints, wheel-rail, soil-structure | Rough global models without contact calibration |
| `MPC184` | Multibody/rigid link | 3 or 6 | Rigid links, joints, large-rotation connections | Small-deflection rigid regions where `CERIG` is simpler |
| `PRETS179` | Pretension | 3 | Prestressed tendons/bolts with pretension sections | Simple equivalent thermal/initial-strain models |

The choice must match the question. A global grillage is not evidence for local slab transverse bending or anchorage stress.

## 2. BEAM188/189

### 2.1 Formulation and KEYOPT

BEAM188 is a 2-node Timoshenko beam including shear deformation. It is suitable for slender to moderately thick members. Key options (verified against the ANSYS Element Reference):

- `KEYOPT(1)`: warping DOF (0 = ignored, 1 or 2 = restrained warping with 7th DOF).
- `KEYOPT(3)`: shape function along length. 0 = linear (default), 2 = quadratic, 3 = cubic.
- `KEYOPT(5)`: 0 = 3D, 1 = 2D XY plane only.

For bridge members with a moment gradient, use at least 8 elements per span with quadratic shape functions or 6-10 elements with cubic shape functions. The validated cantilever benchmark:

| Model | Tip deflection (m) | Comment |
|---|---:|---|
| Linear BEAM188, one element | -6.58e-6 | 1.87x Timoshenko; too flexible |
| Cubic BEAM188, one element, weak-axis section | -8.18e-6 | Wrong section axis |
| Cubic BEAM188, one element, strong-axis section | -3.77e-6 | Correct; Timoshenko estimate ~3.82e-6 |

### 2.2 Sections

Use `SECTYPE` and `SECDATA`; real constants are ignored by BEAM188.

```apdl
SECTYPE,1,BEAM,I
SECDATA,0.60,2.50,1.50,0.20,0.18,0.25
```

For `I` sections: `SECDATA,W1,W2,W3,t1,t2,t3`; W1 and W2 are top and bottom flange widths, W3 is overall depth, t1 and t2 are flange thicknesses, t3 is web thickness. For asymmetric flanges, confirm which of W1/W2 is top in your release's Help before relying on the sign of a composite-section centroid.

```apdl
SECTYPE,2,BEAM,RECT
SECDATA,1.10,0.25
```

For `RECT`: `SECDATA,B,H`; B is along local y, H is along local z. For a horizontal beam with default orientation, local y is vertical, so the first value is the vertical depth. This ordering was verified with the cantilever benchmark.

Other library subtypes (see `SECDATA` Help): `QUAD` (yI,zI,...,Ng,Nh), `CSOLID` (R,N,T), `CTUBE` (Ri,Ro,N), `CHAN`, `Z`, `L`, `T`, and `ASEC` (arbitrary section properties). For `ASEC`, the field order is long and easy to get wrong; copy it from the Help page for your release and verify the resulting section properties with `SECLIST`/`PRINT` output.

### 2.3 Offsets and composite sections

- Default beam offset is to the section centroid (`SECOFFSET,CENT`). If the beam node line is at the slab top or girder top, use `SECOFFSET,USER,y,z` or `SECOFFSET,TOP/BOT` so the section sits at the correct elevation. An offset beam also creates a rigid connection between the node line and the section centroid; check the local axes.
- A composite steel-concrete girder can be represented by (a) a transformed I-section with an equivalent slab flange, (b) a beam flange plus a shell slab with rigid/elastic connectors, or (c) a custom section mesh with multiple materials. Do not use (a) and also include the same slab as a separate shell without adjusting for double counting.
- For a custom built-up section, `SECTYPE,,BEAM,MESH` with a section mesh or `ASEC` can be used. The verified templates use library I/RECT sections for transparency; a custom section should be checked against hand-computed area, Iyy, Izz, and centroid.

### 2.4 Orientation

- Beam along global X, default orientation: local y is parallel to global Y; local z is parallel to global Z. Use this for deck girders and diaphragms along Z (local y remains vertical).
- Inclined arch rib: local y is in the plane of the element x axis and global Y (approximately normal to the arch in its plane); local z is out of plane. A `RECT` with B as in-plane depth and H as out-of-plane width behaves as intended for in-plane arch bending.
- Arbitrary 3D member: define an orientation node K and use `E, I, J, K` (or the meshing equivalent). Check the local triad with `/ESHAPE,1` and a unit-load deflection.

## 3. SHELL181/281

- `SHELL181` is a 4-node shell with 6 DOF per node when bending is active (`KEYOPT(1)=0`). `KEYOPT(3)=0` is reduced integration with hourglass control; `KEYOPT(3)=2` is full integration with incompatible modes. Use `KEYOPT(3)=2` when membrane/bending stress accuracy matters and the mesh is not distorted; otherwise the default is common for large models.
- Uniform thickness: `SECTYPE,1,SHELL` / `SECDATA,t`. Assign with `SECNUM,1`.
- Layered shell: multiple `SECDATA` rows with thickness, material, orientation, and integration points. The exact row format is release-sensitive; check the `SECDATA` Help and the verification example VMR031 for your release.
- Shell normal: pressure acts on a face defined by the element normal. Build top slab, webs, and bottom slab with consistent outward normals. In the box template, the top slab normals point +Y, bottom slab -Y, left web -Z, right web +Z.
- Offsets: default shell offset is the mid-surface. If the shell mesh is on the top surface of a slab, either move it to the mid-surface or set `SECOFFSET` deliberately. Ignoring the offset changes the effective depth and mass distribution.
- Mesh: use quadrilateral meshes on slabs and webs where possible. Avoid triangular collapse at corners unless the geometry demands it. For box-girder distortion, use at least 4-6 elements across each cantilever and web depth; a single element per web cannot capture distortion.

## 4. SOLID185/186/187

- Use solids for local bearing, anchorage, pile caps, wheel contact, and details where shell/beam assumptions fail.
- `SOLID185` with `KEYOPT(2)=0` (full integration) can lock in bending; `KEYOPT(2)=2` (enhanced strain) or `SOLID186` with quadratic displacement is preferred for bending-dominated local models.
- Mesh quality matters more than element count. Check Jacobian ratio, aspect ratio, and warping. A thin-walled box modelled with one linear solid through the wall will be too stiff in bending.
- Submodeling: cut boundaries should be far enough from the hot spot, and displacements from the global model must be interpolated onto the cut. Do not clamp the cut boundary.

## 5. LINK180

- 3D two-node spar with translational DOF only. It carries axial force, no bending. It supports tension-compression, tension-only, and compression-only options, plus plasticity, creep, large deflection, and initial strain.
- In ANSYS 18.0, cross-sectional area is a real constant: `R,10,A_CABLE`. In newer releases (2019+), area is defined with `SECTYPE,id,LINK` / `SECDATA,area`; real constants may be rejected. Confirm the release before mixing syntax.
- Straight two-node links have no transverse stiffness. In a linear modal solve, a cable network can have zero-frequency lateral modes unless stress stiffening is included (`PSTRES,ON` after a prestress pass). This was observed and fixed in the suspension template.
- Tension-only behaviour is nonlinear and needs an iterative solution. A tension-only cable that goes slack in compression changes the stiffness matrix; do not use a tension-only option for a linear modal solve and expect a constant stiffness.
- Cable sag: model the cable as a polyline of links following the initial sag shape, and use `NLGEOM,ON` for the static solution. An equivalent Ernst modulus can approximate sag for linear preliminary analysis, but it must be documented and checked against a nonlinear model.

## 6. COMBIN14, COMBIN39, COMBIN40

### 6.1 COMBIN14

COMBIN14 is a spring-damper. For a single-DOF spring, `KEYOPT(2) > 0` selects the active DOF and the two nodes are normally coincident. Verified setup:

```apdl
ET,2,COMBIN14
KEYOPT,2,2,1     ! UX
KEYOPT,2,3,0     ! longitudinal
ET,3,COMBIN14
KEYOPT,3,2,2     ! UY
KEYOPT,3,3,0
ET,4,COMBIN14
KEYOPT,4,2,3     ! UZ
KEYOPT,4,3,0
R,1,K_H
R,2,K_V
R,3,K_T
```

For each bearing, create a fixed bottom node at the same coordinates as the girder node and connect the girder node and bottom node with three spring elements, one per DOF type. In the verified four-bearing model, the bearing vertical displacement was `-0.234 mm`, matching `W/(4*K_V)` with `W = 1,872,174 N` and `K_V = 2.0e9 N/m`.

For `KEYOPT(2)=0`, the spring acts along the line between two non-coincident nodes with multiple DOF; do not use coincident nodes with `KEYOPT(2)=0`. `KEYOPT(3)=1` is torsional. See the COMBIN14 Help for the full table and real constant order.

### 6.2 COMBIN39/COMBIN40

- `COMBIN39` is a nonlinear force-deflection spring defined by a piecewise-linear curve in real constants. Use it for bearing uplift, gap closure, or nonlinear soil springs. It needs a nonlinear static or transient solution and load stepping.
- `COMBIN40` combines a spring, slider, and damper; it is useful for friction/sliding isolation idealisations. Calibrate friction and slip force against the bearing or isolation system data; do not present it as a detailed contact model.

## 7. MASS21, SURF154, contact, MPC184

- `MASS21`: point mass; use `KEYOPT(3)` to select 3D mass with or without rotary inertia. Add mass only for components not already represented by beam/shell/solid density (e.g. ballast, barrier, vehicle body). Double counting mass is a common cause of low frequencies.
- `SURF154`: surface effect element for pressure and other surface loads. It can apply wind pressure time histories or fluid pressure to solid/shell faces. It does not create fluid flow; wind/aerodynamic coefficients must come from a validated source.
- Contact: `TARGE170` + `CONTA174` for 3D surface-to-surface contact. Key options control behaviour (bonded, no separation, frictionless, frictional, rough), and real constants control normal stiffness, penetration tolerance, and pinball. Generate contact elements with `ESURF` or the Contact Wizard and inspect the contact pair and real constant table. Contact is nonlinear and needs `NLGEOM,ON`, load stepping, and convergence checks.
- `MPC184`: rigid link/beam and joint elements for large-rotation connections. `CERIG` generates linear constraint equations for a rigid region and is restricted to small-deflection analysis. `RBE3` distributes loads without making the region rigid. Choose based on whether the connection is rigid, distributing, or joint-like, and whether rotations are large.

## 8. Materials

- Linear elastic: `MP,EX,mat,E`, `MP,PRXY,mat,nu`, `MP,DENS,mat,rho`, `MP,ALPX,mat,alpha`, `MP,REFT,mat,Tref`. For isotropic steel/concrete these are the baseline.
- Temperature-dependent: `MPTEMP` and `MPDATA`. The temperature table and the `MPTEMP` list must be consistent; a missing temperature point silently changes the interpolation.
- Concrete: nonlinear concrete models in APDL include `TB,CONCRETE` (with `TBOPT`/`TBDATA` depending on release), `TB,MISO`, `TB,DP`, and cracking options. The exact `TBDATA` order is release- and model-specific. Do not paste a concrete `TBDATA` line from an unknown source; read the Material Reference for the target release and verify with a uniaxial cube/cylinder benchmark.
- Steel plasticity: `TB,BKIN`/`TB,KINH`/`TB,MISO` with yield stress and hardening modulus; `TB,PLAS`? Use the Material Reference for the chosen model. For monotonic overloading, a simple bilinear kinematic or multilinear isotropic model is often enough; for cyclic seismic behaviour, kinematic hardening is preferred.
- Creep and shrinkage: use `TB,CREEP` (with the appropriate creep law and `TBDATA` constants) and `TB,CONC`/`TB,CONCRETE` shrinkage options where available. Creep/shrinkage results are strongly time-step dependent; verify against a hand calculation or a documented benchmark.
- Cable material: `E` around 1.95e11 Pa for strand, density 7850 kg/m3; use the actual strand area and strand modulus from the supplier. A solid equivalent area of 0.02 m2 is not the same as 0.02 m2 of strand if the lay angle reduces the effective modulus.

## 9. Mesh strategy

| Model | Mesh target | Reason |
|---|---|---|
| Grillage | 8-12 elements per span per girder; diaphragm stations on nodes | Captures global bending; cubic BEAM188 allows fewer elements but keep load stations |
| Box shell | 6-10 elements per span longitudinally; 2-4 per cantilever; 2-4 per web depth | Captures longitudinal bending and transverse distortion |
| Cable-stayed/suspension | 10 m deck panels, cable anchors at nodes, one or two elements per cable panel | Aligns cables/hangers with deck nodes; avoids eccentric connections |
| Arch | 16-24 rib segments; spandrel columns at every second node | Smooth rib geometry; column forces at nodes |
| Truss | one element per member; nodes at every joint; bracing panels | Pin-jointed topology; no mid-member loads |
| Local solid | at least 2-3 quadratic elements through thickness; graded mesh at hot spot | Avoid locking and capture stress gradient |

Mesh sensitivity checks:

- Re-run with half the element size (or one KEYOPT order higher) and compare the target quantity.
- Compare the first vertical frequency with a simple beam/string estimate.
- Compare midspan deflection with a hand formula where one exists.
- Check reaction sum; it should be mesh-independent.

## 10. Section property sanity checks

Before trusting a beam model, print the computed section properties from the solver output (the `SECLIST`/`PRINT` summary) and compare with hand values:

- Area `A`.
- `Iyy` and `Izz` about the section local axes.
- Torsion constant `J`.
- Shear center and centroid offsets if using an offset or asymmetric section.
- For composite sections, the transformed stiffness and mass per unit length.

A wrong `Izz` by a factor of 2 changes deflection by 2x while the deformed shape still looks plausible. This is exactly the kind of error that a static lint cannot catch; the section-property check is mandatory.
