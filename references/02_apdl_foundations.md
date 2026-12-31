# 02. APDL foundations that prevent silent model errors

This file is a working grammar for bridge macros. It favours commands and idioms that were actually executed in ANSYS 18.0 during the validation campaign. Where a command is release-sensitive, the release is stated.

## 1. Batch structure

A clean macro has this skeleton:

```apdl
/BATCH
/TITLE, 35 M FIVE-GIRDER BRIDGE - SI UNITS
/PREP7
*AFUN,DEG
! parameters, attributes, geometry, mesh, constraints, loads
ALLSEL,ALL
FINISH

/SOLU
ANTYPE,STATIC
SOLVE
FINISH

/POST1
SET,LAST
! result extraction
FINISH
```

Rules verified in ANSYS 18.0:

- `/BATCH` must be the first line of the input file. If a comment precedes it, ANSYS warns "The /BATCH command must be the first line of input" and ignores it.
- `FINISH` leaves the current processor. A new `/SOLU` or `/POST1` after an unclosed `/PREP7` is a common source of confusing state errors.
- `ALLSEL,ALL` before `FINISH` avoids carrying a partial node/element selection into the solution.
- Batch job names such as `run` may collide with an existing lock or output set. Use a project-specific job name. In this workspace a transient licence checkout failure also occurred; retry once before diagnosing the model.
- The default `start.ans` file runs at startup. Do not rely on its defaults for element attributes, units, or display settings.

## 2. Parameters and expressions

```apdl
L       = 35.0
NG      = 5
S_G     = 2.4
NSEG    = 14
DX      = L/NSEG
Z0      = -0.5*(NG-1)*S_G
```

- Parameter names are case-insensitive and may contain underscores. Avoid names that collide with built-in parameters or commands (`I`, `J`, `K`, `PI`, `TIME`, `N`, `E`, `D`, `F`, `R` as a scalar, etc.).
- Use `II`, `JJ`, `KK` for `*DO` indices. In the verified grillage run, using `J` as the POST1 reaction-sum loop index caused the loop to execute once; renaming to `JJ` produced the correct sum.
- Parenthesise expressions in command fields: `N, (JJ-1)*(NSEG+1)+II+1, II*DX, 0, ZG`.
- `**` is exponentiation. `*AFUN,DEG` sets trigonometric functions to degrees; set it explicitly if you use `SIN`/`COS`.
- Use `*DEL, name, , NOPR` only when you deliberately need to undefine a parameter.

## 3. Control flow

APDL conditionals require an asterisk:

```apdl
*IF, II, NE, NSEG/2, THEN
  E, 1+II, 43+II
*ELSEIF, II, GT, 10, THEN
  ! ...
*ELSE
  ! ...
*ENDIF
```

- Bare `IF` is parsed as a parameter name and fails ("No dimensions set for parameter= IF").
- `*DO, II, 1, NG` ... `*ENDDO`; nested loops must use distinct index parameters.
- `*DO` supports a step: `*DO, SD, -1, 1, 2`.
- Do not jump out of a `*DO` with `*CYCLE`/`*EXIT` unless the logic is simple; prefer `*IF` guards. In the arch template the crown column is skipped with nested `*IF` tests.
- `*EXIT` is not a loop break. Use `*IF` or restructure.

## 4. Arrays and file output

```apdl
*DIM,XPOS,ARRAY,21
*DIM,DEFL,ARRAY,21
*DO,II,1,21
  XPOS(II) = (II-1)*1.0
  *GET,DEFL(II),NODE,NMID,U,Y
*ENDDO

*CFOPEN,influence_lines_csv,csv
*VWRITE
('x_m,midspan_defl_m')
*VWRITE,XPOS(1),DEFL(1)
(F10.3,',',E14.6)
*CFCLOS
```

Verified behaviour:

- Array subscripts start at 1.
- `*CFOPEN,name,csv` writes `name.csv` in the working directory. `*CFOPEN,name,,csv` tries to open `csv\name` and fails. The extension is the second field.
- A single `*VWRITE, ARR(1), ...` writes the whole array column-wise. Putting `*VWRITE` inside a `*DO` over array indices duplicated rows in the verified run.
- The format line must immediately follow `*VWRITE` and start with `(`.
- `*VWRITE` with no arguments writes a literal header line.
- `*STATUS` reliably prints one parameter. Use separate `*STATUS` lines for several parameters.

## 5. `*GET` forms used in bridge models

| Purpose | Verified form |
|---|---|
| Nodal displacement | `*GET,UY,NODE,NMID,U,Y` |
| Nodal reaction | `*GET,RFY,NODE,NLEFT,RF,FY` |
| Modal frequency | `SET,1,1` then `*GET,F1,MODE,1,FREQ` |
| Buckling load factor | `SET,1,1` then `*GET,BUCK1,MODE,1,FREQ` |
| Total selected element volume | `ETABLE,EVOL,VOLU` / `SSUM` / `*GET,TVOL,SSUM,0,ITEM,EVOL` |
| Element table listing | `ETABLE,CAX,SMISC,1` / `PRETAB,CAX` |

Pitfalls:

- `*GET, par, NODE, 0, U, Y` is invalid. Use a real node number. To find a node at a coordinate after merging, use `NWORK = NODE(x,y,z)`.
- `*GET` from `ETAB` is less predictable across releases than `PRETAB`; use `PRETAB` for audit tables and parse the solver output if needed.
- For LINK180 in ANSYS 18.0, `SMISC,1` returns axial force; positive is tension in the validated run. Always confirm the sign with a known tension/compression case before using it in a report.
- `*GET` with an undefined node or an unselected entity can leave the parameter undefined and trigger later "Unknown parameter" warnings. Initialise sums to 0 and extract only from existing nodes.

## 6. Selection logic

- `NSEL,S,LOC,X,x1,x2` selects nodes by coordinate; `NSEL,S,NODE,,n1,n2,inc` selects by ID.
- `ESEL,S,ENAME,,180` selects LINK180 elements; `ESEL,S,TYPE,,2` selects by type.
- `ALLSEL,ALL` restores everything. Selections are inherited by subsequent commands and by `SOLVE`.
- A common silent bug: constraining a node that was deleted or renumbered, or applying a load to an unselected node. `D` and `F` only act on selected nodes. Check the solver output for "Specified displacements ... applied only to defined and selected nodes."
- Use components for repeated groups: `CM,BEARING_TOP,NODE`, `CMSEL,S,BEARING_TOP`.
- After `NUMMRG,NODE`, old node numbers may be deleted. Recompute or use coordinate lookup.

## 7. Units

APDL has no unit conversion layer. Every number is in the unit system you choose. Common coherent sets:

| Quantity | SI | mm-N-MPa-t | kip-in-psi |
|---|---|---|---|
| Length | m | mm | in |
| Force | N | N | kip |
| Stress/modulus | Pa | MPa = N/mm2 | psi |
| Density | kg/m3 | t/mm3 (e.g. 7.85e-9 for steel) | kip-s2/in4 |
| Acceleration | m/s2 | mm/s2 | in/s2 |
| Mass | kg | t | kip-s2/in |

A bridge model in `m` and `N` must use `Pa` for `E` and `kg/m3` for density. A model in `mm` and `N` must use `MPa` for `E` and `t/mm3` for density. If you convert only some values, the mode shapes may look plausible while the frequencies and reactions are wrong by orders of magnitude.

Check: total weight `= volume * density * g`. In the verified grillage, `108.1875 m3 * 2500 kg/m3 * 9.81 m/s2 = 2,653,298 N`, which matched the sum of vertical reactions to rounding.

## 8. Coordinate systems and orientation

- Global Cartesian is the default. `LOCAL,id,type,...` creates a local system; `CSYS,id` activates it. Use local systems for curved bridges, skew supports, and inclined cable planes.
- Beam orientation is the most common source of wrong stiffness. For `BEAM188`, the element x axis runs from node I to node J. Without an orientation node, the local y axis is chosen automatically; for a beam along global X, local y is parallel to global Y, so the section's local y is vertical.
- `SECTYPE,,BEAM,RECT` defines `B` along local y and `H` along local z. With a horizontal beam and default orientation, use `SECDATA,depth,width` to put the depth in the vertical plane. A 0.2 x 0.3 cantilever loaded vertically gave 6.58e-6 m with `SECDATA,0.2,0.3` (weak axis) and 3.77e-6 m with `SECDATA,0.3,0.2` (strong axis, cubic element). The Euler/Timoshenko estimate is about 3.8e-6 m.
- For inclined arch ribs or arbitrary 3D members, supply an orientation node K (`E, I, J, K`) or use `LATT`/`LMESH` with orientation controls. The orientation node defines the plane containing the element x and z axes; it must not be collinear with I-J.
- For vertical members, the default orientation is less intuitive; use a square section, a circular section, or an explicit orientation node.

## 9. Mesh and attributes

- `TYPE,itype`, `MAT,mat`, `SECNUM,sec`, `REAL,set` set attributes for subsequently created elements. They are inherited; always set the needed attributes before each group.
- `BEAM188/189` ignore real constants. Use `SECTYPE`/`SECDATA` and `SECNUM`.
- `SHELL181` uses `SECTYPE,,SHELL` + `SECDATA,thickness` for a uniform shell, or layered `SECDATA` rows for a laminate. Use `SECNUM` to assign different thicknesses to top slab, webs, bottom slab, diaphragms.
- `LINK180` in ANSYS 18.0 uses real constant `R,set,area`; newer releases (2019+) moved the area to `SECTYPE,id,LINK` + `SECDATA,area` and may reject real constants. Check the target release. The verified templates use `R` for 18.0 and state this in the header.
- `KEYOPT` changes element behaviour. Set it immediately after `ET` so later readers see it. For BEAM188, `KEYOPT(3)=3` cubic interpolation gave accurate cantilever deflection with one element; the default linear option gave 1.87x the Timoshenko deflection with one element.
- Use at least 8-12 elements per span for global beam models, and more where moment gradient, shear, or local effects matter. Do not report convergence without a second mesh.

## 10. Loads and constraints

- `D,node,DOF,value` constrains a DOF. `D,node,ALL,0` fixes all active DOFs at that node. `D,ALL,UY,0` acts on all selected nodes.
- `F,node,FY,-value` applies a nodal force. `FDELE,ALL,ALL` deletes nodal forces.
- `ACEL,ax,ay,az` applies a uniform acceleration; body force is `-rho*a`. With Y up, `ACEL,0,+9.81,0` is gravity downward.
- `SFBEAM` applies beam surface loads; `SF`/`SFE` apply surface loads to shells/solids. Check the element's face/keypoint convention before using them.
- `TUNIF` sets a uniform temperature; `BF,node,TEMP,value` sets nodal temperature; `MP,ALPX` and `MP,REFT` define thermal expansion and reference temperature.
- `LSCLEAR` is not a universal "clear all loads" button. In multi-step models, delete the specific loads (`FDELE`, `DDELE`, `SFLDELE`, etc.) and verify the load step table.

## 11. Solver controls

```apdl
/SOLU
ANTYPE,STATIC
NLGEOM,ON
NSUBST,20,100,10
AUTOTS,ON
SOLVE
FINISH
```

- `NLGEOM,ON` is required for cable sag, large rotations, and follower loads. It changes the meaning of "small deflection" assumptions.
- `NSUBST,NSBSTP,NSBMX,NSBMN` controls substeps; `AUTOTS,ON` allows cutback.
- `OUTRES,ALL,ALL` writes all result items at all substeps; use it deliberately because it increases file size.
- `MODOPT,LANB,nmodes` requests Lanczos modes; `MXPAND,nmodes,,,YES` expands element results for mode shapes.
- After a nonlinear static solve, a prestressed modal solve with `PSTRES,ON` directly following `NLGEOM,ON` is rejected in ANSYS 18.0. Re-solve a linear static case with `NLGEOM,OFF` and `PSTRES,ON`, then run modal with `PSTRES,ON`.
- Eigen-buckling requires a prior static solve with `PSTRES,ON` to produce the `.esav` file. Then `ANTYPE,BUCKLE`, `BUCOPT,LANB,n`, `MXPAND,n`, `SOLVE`.

## 12. Postprocessing discipline

- `SET,LAST` selects the last result set for static; for multiple load steps use `SET,LSTEP,SBSTEP`.
- `ETABLE,label,item,comp` defines an element table; `SSUM` sums it; `PRETAB,label` lists values for audit.
- `/ESHAPE,1` with `EPLOT` renders beam sections and shell thickness as solids for visual checking. It does not validate the model.
- Always list reactions (`PRRSOL`) as well as summing them. In the grillage verification, summing only one pair of bearings initially looked plausible but was wrong; the full `PRRSOL` listing showed different reactions at interior girders and the total matched the mass.
- Report displacements in the declared unit and sign convention. A negative UY is downward with Y up.
- Save the `.out`, `.err`, and `.stat` files. The `.out` contains the warning/error counts, element tables, mode list, and mass summary.
