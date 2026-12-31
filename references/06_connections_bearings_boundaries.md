# 06. Connections, bearings, and boundary conditions

Most "wrong APDL bridge results" are not element errors. They are connection and boundary errors: a bearing that became a clamp, a diaphragm that was never connected, a deck and tower that share coordinates but not a node, or a cable anchor placed at a node that does not exist. This file is a checklist for those decisions.

## 1. DOF bookkeeping

| Component | Element | Active DOFs | What must be connected |
|---|---|---|---|
| Deck girder | `BEAM188` | UX, UY, UZ, ROTX, ROTY, ROTZ | Adjacent girder elements share nodes; diaphragms share girder nodes or use rigid links |
| Deck slab | `SHELL181` | UX, UY, UZ, ROTX, ROTY, ROTZ | Shared nodes with webs; offset if mid-surface differs from girder node line |
| Truss/cable | `LINK180` | UX, UY, UZ | Shared nodes at joints; no rotational continuity |
| Bearing spring | `COMBIN14` | One selected DOF per element | Two coincident nodes (one fixed, one on structure) for `KEYOPT(2)>0` |
| Bearing/contact | `CONTA174`/`TARGE170` | UX, UY, UZ | Contact and target surfaces must be coincident or within the pinball region |
| Rigid link | `CERIG` / `MPC184` | 6 or 3 | Master/independent node and dependent nodes; avoid over-constraining |

A beam node has rotational DOF. A link node does not. If a link is connected directly to a beam node, the beam rotation is not transferred through the link; the link only supplies a force at that node. This is correct for a pin-ended hanger or truss member, but wrong if the connection is intended to be rigid.

## 2. Bearing idealisations

### 2.1 Fixed bearing

- Restrains translations in all three directions: `D,node,UX,0`, `D,node,UY,0`, `D,node,UZ,0`.
- May or may not restrain rotations depending on the bearing type. A pot bearing or a fixed spherical bearing restrains rotations partially; a fully fixed `D,ALL,ALL,0` is a clamped support and should be used only when the pier/bearing system justifies it.
- If the bearing sits under a girder web, apply the restraint at the bearing node, not at the girder centroid. Use a rigid link or a short beam if the bearing node is offset from the girder node line.

### 2.2 Sliding/expansion bearing

- Restrains vertical and transverse movement: `UY=0`, `UZ=0`.
- Free longitudinally: no `UX` restraint.
- May have a guided direction; if the bearing is guided transversely, `UZ=0`; if it is free transversely (rare for bridge bearings), omit `UZ`.
- A sliding bearing still transfers transverse load; do not release `UZ` unless the bearing is designed to slide in both directions.

### 2.3 Elastomeric bearing as springs

Use three `COMBIN14` elements per bearing, one for each translational DOF, with coincident nodes. In the verified model:

```apdl
ET,2,COMBIN14
KEYOPT,2,2,1     ! UX
KEYOPT,2,3,0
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

For each bearing, create a fixed bottom node at the same coordinates as the girder node and connect them with the three spring types. Verify:

- Bearing vertical displacement under a known load equals `P/K_V`.
- Total spring reaction equals the applied vertical load.
- The bearing does not create a torsional mechanism; two bearings under two girders or a rotational spring are needed if the deck is modelled as a single spine.

If the bearing can uplift or slide with friction, a linear `COMBIN14` is not enough. Use `COMBIN39` (gap/compression-only curve), `COMBIN40` (spring-slider), or `CONTA174` contact. A bearing that is linearly bonded in tension will hide uplift and give unconservative anchor forces.

### 2.4 Bearing stiffness values

Do not invent stiffness. Sources:

- Bearing manufacturer data or test certificates (vertical, shear, rotational stiffness).
- Code/design calculations for laminated elastomeric bearings (shape factor, rubber shear modulus, layer thickness).
- System identification from measured bridge frequencies/mode shapes, with uncertainty bounds.

Record units (N/m, N·m/rad) and whether the stiffness is per bearing or per pier line.

## 3. Rigid links and constraint equations

### 3.1 When to use what

| Connection | Small deflection | Large rotation / nonlinear |
|---|---|---|
| Rigid region (deck slab to girder, bearing to web) | `CERIG` | `MPC184` rigid beam/link or a local solid/shell model |
| Equal DOF at coincident nodes | `CP` | `CP` remains linear; use contact/MPC for nonlinear |
| Load distribution without making region rigid | `RBE3` (if available) or `MPC184` distributing | `RBE3` is linear; use contact/MPC for nonlinear |
| Pinned connection | Shared node with rotations free, or `MPC184` hinge | `MPC184` joint |
| Elastic connection | `COMBIN14`/`COMBIN39` springs | Nonlinear springs/contact |

`CERIG, MASTER, SLAVE, Ldof...` generates linear constraint equations for a rigid region. The Help explicitly notes that `CERIG` is restricted to small-deflection analysis and that large numbers of dependent nodes can create expensive constraint equations. Use it for small-deflection composite action or rigid diaphragms, not for a cable-stayed tower joint undergoing large rotation.

### 3.2 Coupling (`CP`)

`CP,NSET,lab,node1,node2,...` ties the same DOF of the listed nodes to a single value. It is simple and effective for coincident nodes of different element types, e.g. a beam node and a shell node that should share translation.

Limitations:

- `CP` ties only the listed DOF. Coupling `ALL` for beam-to-shell is not meaningful because the shell has rotational DOF while a link does not; coupling `UX,UY,UZ` alone leaves rotations free.
- Over-coupling creates artificial rigidity. A single `CP` set can only tie one DOF; use separate sets for UX, UY, UZ.
- `CPINTF,lab,tol` ties coincident nodes within tolerance; check that it does not tie nodes across a joint that should slip.

### 3.3 Constraint equations (`CE`)

`CE,NEQN,CONST,...` defines a linear relation between DOFs. It is powerful for eccentric connections, rigid links between non-coincident nodes, and custom constraints. The field list is long (node, DOF, coefficient triples), and a sign error produces a wrong but solvable model. For most bridge connections, `CERIG`, `MPC184`, or springs are less error-prone. If you use `CE`, verify with a simple rigid-link benchmark and list the equations (`CELIST`).

## 4. Diaphragms and cross frames

- **Girder bridges**: diaphragms at supports and midspan connect girders transversely. In a grillage, they are beam elements between girder nodes. In a shell model, they are shell plates or beam frames between webs. Omitting them changes load distribution and lateral-torsional behaviour.
- **Box girders**: diaphragms at supports transfer bearing reactions and restrain web distortion; end diaphragms close the box. Model them with shell elements of the diaphragm thickness, or with beams if only global stiffness is needed.
- **Steel plate girders**: cross frames are typically X-braced frames or solid plate diaphragms. A cross frame provides shear stiffness but little bending; model it with `LINK180` diagonals or `BEAM188` members, not a solid shell unless the diaphragm is a solid plate.
- **Skew bridges**: diaphragms/cross frames should follow the skew or radial layout. An orthogonal diaphragm on a skewed bridge creates a different load path.
- **Cable-stayed/suspension decks**: cross beams at cable/hanger stations are part of the deck system; if the deck is a single spine, torsional stiffness is missing. Use two edge girders with cross beams or a shell deck for torsion.

## 5. Deck-to-girder and slab-to-girder connections

- **Shared nodes**: simplest and stiffest. The slab and girder share nodes at the interface. If the slab mid-surface is above the girder top, use a rigid link or an offset beam/shell to avoid an eccentricity error.
- **Rigid links**: connect slab nodes to girder top nodes with `CERIG` or `MPC184`; this transfers bending and shear but assumes full composite action. Check stud capacity separately.
- **Elastic shear connectors**: discrete `COMBIN14` springs along the span with stiffness calibrated from stud tests/code. This captures partial interaction and slip; it needs a nonlinear/iterative check if studs yield.
- **Double counting**: do not put the slab in the beam's top flange and also mesh it as a shell. Choose one representation for stiffness and mass.

## 6. Cable-deck and hanger-deck connections

- Cable/hanger anchors must coincide with deck nodes. If the anchor is between nodes, refine the mesh or use a rigid link from the anchor to the nearest deck node; a link attached mid-element is not connected.
- A cable anchored to a single spine transfers no torsion. For twin-girder or shell decks, attach cables to the edge girder/shell node at the correct transverse offset.
- Main cables over tower tops share a node with the tower top or connect through a saddle element. If the cable and tower top are separate coincident nodes, they are not connected unless you merge them or add a constraint.
- Hangers are pin-ended links; they should not transfer deck rotation. If a hanger is modelled as a beam, its bending stiffness adds an unintended rotational restraint.

## 7. Tower/pylon-to-deck connections

- **Monolithic**: deck and tower share a node or a rigid link. This transfers moments and shears; use for integral/rigid-frame systems.
- **Bearings**: deck node is separate from the tower node at the same location, with vertical/transverse restraints or springs. Longitudinal restraint depends on the bearing layout (fixed at one tower, sliding at the other).
- **Tuned mass dampers/links**: use `COMBIN14`/`COMBIN40` or `MPC184` depending on the device; calibrate properties.
- In the single-pylon cable-stayed template, the deck-pylon joint is monolithic (shared node) and the deck is supported at the abutments. The template states this limitation; a real bridge may have bearings at the pylon and a different moment distribution.

## 8. Abutments, piers, and foundations

- **Abutments**: bearings at the deck ends; backfill soil springs if abutment stiffness matters; expansion joints release longitudinal movement. Do not clamp the deck end to the abutment unless it is an integral abutment.
- **Piers**: model pier columns with `BEAM188` from foundation to cap; cap as rigid beam or shell/solid; bearings on the cap. Pier stiffness affects longitudinal load distribution and seismic response.
- **Fixed pier vs fixed bearing**: for a continuous bridge, usually one pier line is fixed longitudinally and other bearings slide. If the deck is continuous and all bearings are elastomeric, the longitudinal stiffness is shared by all bearings; model springs, not a single fixed node.
- **Foundation**: fixed base at the pile cap is a common simplification; for soft soil or seismic SSI, use soil springs or a continuum model. State the fixity assumption.
- **Integral abutments**: deck and abutment are monolithic; longitudinal movement is restrained by abutment/backfill stiffness. Model the abutment and soil springs explicitly.

## 9. Constraint counting and mechanism checks

A 3D beam model needs six independent constraints to remove rigid-body motion, plus stability against local mechanisms. Common mechanisms:

| Symptom | Likely cause | Fix |
|---|---|---|
| Small pivot at `ROTX` | Single line of beams on one bearing line; no torsional restraint | Constrain `ROTX` at supports or use two girders/shell |
| Small pivot at `UZ` at a top chord node | Top lateral system not connected to supports (no portal/cross frames) | Add end portal diagonals or cross frames |
| Small pivot at `UX` at a girder end | Only one girder fixed, others not connected longitudinally by diaphragms or the fixed node is disconnected | Check node numbering, diaphragm connectivity, and bearing restraints |
| Zero-frequency modes | Mechanism, disconnected node, cable without stress stiffening | Fix mechanism; use prestress/stress stiffening for cables |
| Very large deflection localized at one node | Missing element, duplicate coincident nodes, wrong node ID | List elements attached to the node; merge duplicates correctly |
| Rigid-body motion in modal | Insufficient supports | Count constraints and check each direction |

Use `PRRSOL` and `PRNSOL` to audit reactions and displacements. A solver that converges is not proof of a valid model; a model can be stable and still have the wrong supports.

## 10. Boundary condition checklist

- [ ] Every bearing has a defined vertical restraint or spring.
- [ ] Transverse restraint is defined at each bearing line; plan rotation about Y is prevented.
- [ ] Longitudinal restraint is defined at exactly the intended fixed pier/bearing(s), not at every bearing.
- [ ] Rotational restraint is consistent with the bearing type; single-spine models have `ROTX` restraint.
- [ ] Pier/abutment fixity is stated; soil springs are calibrated if used.
- [ ] Rigid links do not over-constrain or create artificial stiffness.
- [ ] Cables/hangers share nodes with deck/tower or are connected by explicit links.
- [ ] Diaphragms/cross frames connect the girders/webs they are meant to tie.
- [ ] No constrained node is disconnected from all elements.
- [ ] Thermal movement is not restrained by accidental `UX` clamps.
- [ ] Constraint reactions sum to applied load and show no unexpected uplift or tension.
