# 08. Verified APDL command cards

These cards cover commands used in the verified templates and the most common bridge-model extensions. Fields shown are the ones relevant to bridge work; optional trailing fields are omitted. For the full field list, use the ANSYS Help for your release. Do not guess omitted fields.

## 1. Session and processor control

| Command | Purpose | Notes |
|---|---|---|
| `/BATCH` | Batch input mode | Must be the first line of the input file |
| `/TITLE,text` | Job title | Free text after comma |
| `/PREP7` | Enter preprocessor | Define elements, sections, materials, nodes, elements, constraints, loads |
| `/SOLU` | Enter solution processor | Analysis type, loads, solve controls |
| `/POST1` | Enter general postprocessor | Result extraction, plots, element tables |
| `/POST26` | Time-history postprocessor | Transient/harmonic time histories |
| `FINISH` | Exit current processor | Required before switching processors |
| `/CLEAR` | Clear database | Use at the start of a standalone macro; beware of clearing `start.ans` settings |
| `/EXIT` | Exit ANSYS | Avoid in batch macros; use `FINISH` |
| `/FILNAME,name` | Change job name | Optional |
| `ALLSEL,ALL` | Select all entities | Restore selection before `FINISH` |
| `*AFUN,DEG` | Trigonometric functions in degrees | Default is radians; set explicitly if using `SIN`/`COS` |

## 2. Element and section definition

### `ET`

```apdl
ET,ITYPE,Ename
```

Example: `ET,1,BEAM188`. Optional fields after `Ename` are `KOP1...` for older key options; prefer `KEYOPT` for clarity. `ITYPE` must be positive and unique.

### `KEYOPT`

```apdl
KEYOPT,ITYPE,KNUM,VALUE
```

Example: `KEYOPT,1,3,3` sets BEAM188 cubic shape functions. Set immediately after `ET`. For COMBIN14, `KEYOPT,2,2,1` selects UX; `KEYOPT,2,3,0` selects longitudinal behaviour.

### `SECTYPE`

```apdl
SECTYPE,SecID,Type,Subtype
```

Examples:

- `SECTYPE,1,BEAM,I`
- `SECTYPE,2,BEAM,RECT`
- `SECTYPE,3,BEAM,CTUBE`
- `SECTYPE,4,SHELL`
- `SECTYPE,5,LINK` (newer releases for LINK180 area; verify release)

`SecID` is referenced by `SECNUM`.

### `SECDATA`

```apdl
SECDATA,VAL1,VAL2,...
```

Field meanings depend on the preceding `SECTYPE`:

| Section | Fields (verified from Help) |
|---|---|
| `BEAM,RECT` | `B,H,Nb,Nh`; B along local y, H along local z; Nb/Nh optional mesh cells |
| `BEAM,I` | `W1,W2,W3,t1,t2,t3`; W1/W2 top/bottom flange widths, W3 overall depth, t1/t2 flange thickness, t3 web thickness |
| `BEAM,T` | `W1,W2,t1,t2`; W1 flange width, W2 overall depth, t1 flange thickness, t2 stem thickness |
| `BEAM,CTUBE` | `Ri,Ro,N`; inner radius, outer radius, number of cells around circumference |
| `BEAM,CSOLID` | `R,N,T`; radius, circumferential cells, radial cells |
| `BEAM,CHAN` | `W1,W2,W3,t1,t2,t3`; channel dimensions |
| `BEAM,ASEC` | Arbitrary section properties; long field list; verify from Help |
| `SHELL` | `thickness` for uniform shell; layered rows for laminates |
| `LINK` | `area` (newer releases; not used in the ANSYS 18.0 verified templates) |

### `SECNUM`

```apdl
SECNUM,SecID
```

Assigns the section to subsequently created elements. Use `SECNUM,0` only if the element type ignores sections and the release accepts it; in the verified templates, section IDs remain assigned but LINK180/COMBIN14 ignore them.

### `SECOFFSET`

```apdl
SECOFFSET,Location
```

Locations include `CENT` (centroid), `TOP`, `BOT`, `MID` (shell mid-surface), and `USER`. Use `USER` with offsets only after confirming the sign convention and local axes. An offset section changes the effective member depth and introduces a rigid offset between the node line and the section centroid.

## 3. Material definition

### `MP`

```apdl
MP,Lab,MAT,Value
```

Common labels: `EX`, `EY`, `EZ`, `PRXY`, `PRYZ`, `PRXZ`, `DENS`, `ALPX`, `ALPY`, `ALPZ`, `REFT`, `GXY`, `GYZ`, `GXZ`. Example:

```apdl
MP,EX,1,3.45E10
MP,PRXY,1,0.20
MP,DENS,1,2500
MP,ALPX,1,1.0E-5
MP,REFT,1,20
```

`MP` is the command; `MPA` is not an APDL material command. Use `MPTEMP`/`MPDATA` for temperature-dependent properties and verify the temperature table.

### `TB` / `TBDATA`

Material nonlinearity and creep use `TB,Lab,MAT,,,NTEMP` followed by `TBDATA` rows. The field order is model-specific. Concrete, steel plasticity, creep, and concrete cracking must be copied from the Material Reference for the target release, not from an unverified web snippet. Verify with a uniaxial benchmark before using in a bridge model.

## 4. Nodes, elements, and merging

### `N`

```apdl
N,NPT,X,Y,Z
```

Example: `N,(JJ-1)*(NSEG+1)+II+1,II*DX,0,ZG`. Node numbers must be positive integers; expressions are allowed. Duplicate node numbers move the existing node rather than create a new one.

### `E`

```apdl
E,I,J,K,L
```

For a 2-node beam/link: `E,N1,N2`. For BEAM188, a third node `K` is an orientation node: `E,N1,N2,N3`. For a 4-node shell: `E,N1,N2,N3,N4`. Higher-order elements may need `EMORE` for nodes beyond the first eight; check the Element Reference.

### `NUMMRG`

```apdl
NUMMRG,Lab,TOLER
```

Example: `NUMMRG,NODE,1.0E-4` merges coincident nodes within tolerance. It updates element connectivity and deletes duplicate nodes. Do it after element creation; do not use old node IDs afterwards. `NUMCMP` compresses numbering and also invalidates old IDs.

### `NODE(x,y,z)`

Function returning the node number at a coordinate, e.g. `NWORK = NODE(0.5*L,0,0)`. Useful after merging. If several nodes share the coordinate, confirm which one is returned; merge first.

## 5. Boundary conditions and loads

### `D`

```apdl
D,Node,Lab,Value
```

Examples: `D,1,ALL,0`; `D,NLEFT,UY,0`; `D,ALL,UZ,0`. Acts on selected nodes only. `DDELE,Node,Lab` deletes a constraint.

### `F`

```apdl
F,Node,Lab,Value
```

Examples: `F,5,FY,-1.0E6`; `F,NMID,FX,1.0E5`. Acts on selected nodes only. `FDELE,ALL,ALL` deletes nodal force loads.

### `ACEL`

```apdl
ACEL,ACELX,ACELY,ACELZ
```

Example: `ACEL,0,9.81,0` with Y up loads downward because ANSYS body force is `-rho*a`. Verified by sign reversal in the grillage model. `ACEL,0,0,0` removes acceleration.

### `SFBEAM`

Applies a beam surface load (pressure or general) to selected beam elements. Syntax includes element, load key, lab, value at I/J, and offsets. Check the BEAM188 Element Reference for load keys and sign; use a simple simply supported beam to verify the total applied load before using it on a bridge.

### `SF` / `SFE`

`SF` applies surface loads to nodes of selected elements; `SFE` applies element surface loads on a specified face. Face numbering is element-specific. For shells, confirm the top/bottom face and normal direction.

### `TUNIF` / `BF`

`TUNIF,value` applies a uniform temperature to all nodes; `BF,Node,TEMP,value` applies a nodal body temperature. For thermal stress, define `MP,ALPX` and `MP,REFT`.

## 6. Connections

### `CP`

```apdl
CP,NSET,Lab,Node1,Node2,...
```

Example: `CP,1,UX,10,22,34` ties UX of nodes 10, 22, 34. Use separate sets for UX, UY, UZ. `CPINTF,Lab,TOLER` couples coincident selected nodes.

### `CE`

```apdl
CE,NEQN,CONST,Node1,Lab1,C1,Node2,Lab2,C2,...
```

Defines a linear constraint equation. The equation is `CONST + sum(Ci * DOF_i) = 0`. Verify with `CELIST` and a simple benchmark. Prefer `CERIG` or `MPC184` for standard rigid connections.

### `CERIG`

```apdl
CERIG,INDEPEND,DEPEND,Ldof
```

Example: `CERIG,100,ALL,UXYZ` makes all selected nodes dependent on node 100 in translation. `Ldof` can be `ALL`, `UXYZ`, `RXYZ`, or a specific DOF. The Help notes it is restricted to small-deflection analysis and may generate large constraint equations. Do not use it for large-rotation cable-stayed tower joints.

### `MPC184`

```apdl
ET,id,MPC184
KEYOPT,id,1,option
```

MPC184 provides rigid link/beam and joint options. The `KEYOPT(1)` option numbers and joint definitions are release-specific; read the MPC184 Element Reference and verify a simple rigid-link benchmark. Use MPC184 for large-rotation rigid links and joints; use `CERIG` for small-deflection rigid regions.

## 7. Solution commands

### `ANTYPE`

```apdl
ANTYPE,Status
```

Status: `STATIC` (or 0), `BUCKLE` (1), `MODAL` (2), `HARMIC` (3), `TRANSIENT` (4), `SPECTR` (8). In ANSYS 18.0, `ANTYPE,BUCKLE` requires a prior static `PSTRES,ON` pass; `ANTYPE,MODAL` with `PSTRES,ON` after `NLGEOM,ON` is rejected.

### `NLGEOM`, `NSUBST`, `AUTOTS`

```apdl
NLGEOM,ON
NSUBST,20,100,10
AUTOTS,ON
```

`NSUBST,NSBSTP,NSBMX,NSBMN` sets initial, maximum, and minimum substeps. `AUTOTS,ON` allows automatic time-step adjustment.

### `MODOPT` / `MXPAND`

```apdl
MODOPT,LANB,10
MXPAND,10,,,YES
```

`LANB` is the block Lanczos method. `MXPAND` expands modes and element results for plotting. For buckling, use `BUCOPT,LANB,3` instead of `MODOPT`.

### `PSTRES`

```apdl
PSTRES,ON
```

Stores stress stiffness for a subsequent prestressed modal or buckling analysis. It must be set in the static pass that generates the stress state. For nonlinear static + modal, re-solve a linear static pass with `PSTRES,ON` before modal.

### `BUCOPT`

```apdl
BUCOPT,LANB,3
```

Requests three buckling modes using the Lanczos method. Use with `ANTYPE,BUCKLE` and `MXPAND,3,,,YES`.

### `SOLVE`

```apdl
SOLVE
```

Starts the solution for the current load step. In a multi-step loop, change loads and call `SOLVE` for each step; check the load step table.

## 8. Postprocessing

### `SET`

```apdl
SET,LSTEP,SBSTEP
```

Examples: `SET,LAST`; `SET,1,1`; `SET,II,1` for the II-th load step. In the influence-line template, each `SOLVE` created a load step, and `SET,II,1` selected it.

### `*GET`

```apdl
*GET,Par,Entity,ENTNUM,Item1,IT1NUM,Item2,IT2NUM
```

Verified forms:

- `*GET,UY,NODE,NMID,U,Y`
- `*GET,RFY,NODE,NLEFT,RF,FY`
- `*GET,F1,MODE,1,FREQ`
- `*GET,TVOL,SSUM,0,ITEM,EVOL`
- `*GET,BUCK1,MODE,1,FREQ` after `SET,1,1` in a buckling postprocessing step

`NODE,0` is invalid. `*GET` from an unselected or nonexistent entity may leave the parameter undefined.

### `ETABLE`, `SSUM`, `PRETAB`, `PRRSOL`

```apdl
ETABLE,EVOL,VOLU
SSUM
*GET,TVOL,SSUM,0,ITEM,EVOL
PRETAB,CAX
PRRSOL,FY
```

`ETABLE` stores an element result item; `SSUM` sums the active table; `PRETAB` lists it; `PRRSOL` lists reactions. For LINK180 in ANSYS 18.0, `ETABLE,CAX,SMISC,1` gives axial force (positive tension in the verified run); select LINK180 elements before `PRETAB` to avoid listing beam results.

## 9. APDL programming

### `*DO` / `*ENDDO`

```apdl
*DO,II,1,NG
  ...
*ENDDO
```

Use `II`, `JJ`, `KK`, not `I`, `J`, `K`. Nested loops need distinct indices.

### `*IF` / `*ELSEIF` / `*ELSE` / `*ENDIF`

```apdl
*IF,II,NE,NSEG/2,THEN
  ...
*ELSEIF,II,GT,NSEG,THEN
  ...
*ELSE
  ...
*ENDIF
```

Operators: `EQ`, `NE`, `LT`, `LE`, `GT`, `GE`. Bare `IF` is invalid.

### `*DIM`

```apdl
*DIM,Name,ARRAY,N
```

Declares an array with indices `1..N`. `TABLE` arrays use row/column indexing with a zero row/column for the independent variable.

### `*VWRITE` and `*CFOPEN`

```apdl
*CFOPEN,out_csv,csv
*VWRITE
('x,value')
*VWRITE,ARR1(1),ARR2(1)
(F10.3,',',E14.6)
*CFCLOS
```

One `*VWRITE` with array names writes the full arrays; avoid `*VWRITE` inside a `*DO` over array indices. The format line follows immediately.

### `*STATUS`

```apdl
*STATUS,UY_MID
*STATUS,RY_SUM
```

One parameter per `*STATUS` is reliable. `*STATUS` prints the parameter name and value in the `.out` file.

## 10. Commands to avoid or treat with caution

| Command / pattern | Issue | Safer alternative |
|---|---|---|
| `MPA,...` | Not an APDL material command | `MP,...` |
| `IF (...) THEN` | Bare `IF` parsed as parameter | `*IF,val,OP,val,THEN` |
| `*GET,...,NODE,0,...` | Node 0 undefined | Real node number or `NODE(x,y,z)` |
| `*CFOPEN,name,,csv` | Tries to open `csv\name` | `*CFOPEN,name,csv` |
| `*VWRITE` inside `*DO` over array indices | Duplicates rows | Single `*VWRITE,ARR(1),...` |
| `J` as POST1 loop index | Loop may execute once | `II`, `JJ`, `KK` |
| `BEAM188` + `R` | Real constants ignored | `SECTYPE`/`SECDATA`/`SECNUM` |
| `LINK180` + `R` in 2019+ | Real constants may be rejected | `SECTYPE,LINK` + `SECDATA,area` (verify release) |
| `COMBIN14` `KEYOPT(2)=0` with coincident nodes | Zero-length spring direction undefined | Set `KEYOPT(2)` to the active DOF |
| `ANTYPE,BUCKLE` alone | Missing `.esav` prestress | Static `PSTRES,ON` pass first |
| `ANTYPE,MODAL` + `PSTRES,ON` after `NLGEOM,ON` | Rejected in ANSYS 18.0 | Linear static `PSTRES,ON` pass, then modal |
| `CERIG` for large rotations | Small-deflection only | `MPC184` or local nonlinear model |
| `D,ALL,UX,0` after a partial selection | Restrains only selected nodes | `ALLSEL,ALL` before global `D,ALL,...` |
