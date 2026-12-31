# ANSYS APDL Bridge Modeling Skill

An agent skill and an offline knowledge atlas for building, reviewing and debugging ANSYS Mechanical APDL models of bridges. It is built around one rule: **a model is only as good as the evidence behind it**. Every command pattern in this repository was either executed in ANSYS 18.0 or is explicitly labelled as documentation-level knowledge.

<p>
  <img alt="license" src="https://img.shields.io/badge/license-MIT-blue">
  <img alt="ANSYS" src="https://img.shields.io/badge/ANSYS%20MAPDL-18.0%20verified-0f766e">
  <img alt="templates" src="https://img.shields.io/badge/verified%20templates-9-db2777">
  <img alt="pitfalls" src="https://img.shields.io/badge/documented%20pitfalls-20-dc2626">
  <img alt="records" src="https://img.shields.io/badge/bibliographic%20records-6%2C678-475569">
  <img alt="atlas" src="https://img.shields.io/badge/atlas%20nodes-122%20%2F%20links-309-2563eb">
</p>

![APDL Bridge Atlas - knowledge graph](docs/assets/atlas-graph-en.png)

## What is in this repository

| Part | Location | What it does |
|---|---|---|
| Agent skill | `SKILL.md` | Entry point for an AI agent: routing, workflow, idealisation selection, command conventions and reporting rules |
| Reference library | `references/01`-`09` | Nine documents: drawing intake, APDL foundations, elements and sections, bridge typologies, loads and analyses, connections and bearings, verification and pitfalls, command cards, evidence |
| Verified templates | `assets/templates/` | Nine complete APDL models that ran in ANSYS 18.0 with 0 errors and 0 warnings |
| Verification records | `verification/` | Machine-readable records with input SHA-256, lint result, parsed `*STATUS` values and the solver log for every template |
| Deterministic tools | `scripts/` | BridgeSpec QA gate, APDL linter, parametric generator, solver wrapper |
| Bibliography | `sources/` | 6,678 records in JSONL, CSV, BibTeX, RIS and a compact index for the atlas |
| 3D knowledge atlas | `atlas/` | Offline desktop application (Electron) with bilingual graph, template gallery, evidence library and guide |
| Windows executable | `dist/APDL-Bridge-Atlas-win32-x64/` | Built desktop application, double-click `APDL-Bridge-Atlas.exe` |
| Documentation | `docs/` | Bilingual user guides with screenshots |

## Verified results

All numbers below were parsed from the solver output files in `verification/logs/`. Each template has a record in `verification/templates/` with the SHA-256 of the exact input that produced it.

| # | Template | Analysis | Key results | Status |
|---|---|---|---|---|
| 01 | Simply supported T-girder grillage | static, modal | midspan UY -27.209 mm; volume 108.1875 m3; total reaction 2,653,298 N = self weight; f1-f3 2.759 / 3.251 / 3.570 Hz | 0 errors, 0 warnings |
| 02 | Three-span continuous box girder (SHELL181) | static, modal | midspan UY -3.395 mm; volume 720.48 m3; total reaction 17,669,772 N; f1-f3 5.757 / 8.017 / 9.535 Hz | 0 errors, 0 warnings |
| 03 | Single-pylon cable-stayed bridge | static, modal | deck UY -53.56 mm at 50 m from tower; tower-top UX -0.94 mm; 8 cables in tension 316.8-800.2 kN; 20 modes 0.107-1.634 Hz | 0 errors, 0 warnings |
| 04 | Twin-rib arch bridge | static, modal | apex UY -2.233 mm; quarter point -9.544 mm; volume 583.205 m3; total reaction 14,303,108 N; f1-f3 0.394 / 0.846 / 1.462 Hz | 0 errors, 0 warnings |
| 05 | Three-span suspension bridge | NLGEOM static, prestressed modal | midspan UY -0.731 m (linear solve gave 4.97 m); tower-top UX 0.0917 m; total reaction 228,023,873 N; f1-f3 0.173 / 0.228 / 0.231 Hz | 0 errors, 0 warnings |
| 06 | 80 m through-truss bridge | static, modal | midspan UY -82.60 mm; volume 12.0619 m3; total reaction 1,928,873 N = self weight + 1 MN; f1-f3 1.949 / 3.168 / 4.164 Hz | 0 errors, 0 warnings |
| 07 | Two girders on four elastomeric bearings | static, modal | midspan UY -50.41 mm; bearing settlement -0.2340 mm = W/(4*K_V); total reaction 1,872,174 N; f1-f3 2.563 / 3.216 / 3.681 Hz | 0 errors, 0 warnings |
| 08 | 30 m pier eigenvalue buckling | buckling | first factor 16.3288 (Euler estimate 16.34); second factor equal (square section) | 0 errors, 0 warnings |
| 09 | Moving load influence line | 21 static steps | peak deflection -0.04673 m vs Euler-Bernoulli -0.04650 m (0.49 %); CSV 22 lines | 0 errors, 0 warnings |

Two additional models generated from `assets/schemas/bridge_spec.example.json` were also run in ANSYS 18.0 and are verified: a rigid-bearing grillage (`verification/generated_grillage_example.verification.json`) and a spring-bearing variant (`verification/generated_grillage_spring.verification.json`), both 0 errors and 0 warnings.

## Repository layout

```
ANSYS_skill/
├── SKILL.md                      agent skill entry point
├── references/                   9 knowledge documents
├── assets/
│   ├── templates/                9 verified APDL models
│   └── schemas/                  BridgeSpec example
├── scripts/
│   ├── model_qa.py               BridgeSpec QA gate
│   ├── apdl_guard.py             static APDL linter
│   ├── generate_bridge_model.py  parametric grillage generator
│   └── run_ansys_check.py        lint + solve + verification record
├── tools/
│   ├── collect_sources.py        bibliography collector (OpenAlex + curated)
│   ├── run_ansys.py              MAPDL batch runner
│   ├── build_atlas_data.py       knowledge graph builder
│   └── atlas_kg_*.py             knowledge graph content
├── sources/                      6,678 records (jsonl, csv, bib, ris)
├── verification/                 records, logs, generated examples
├── atlas/                        desktop application source
├── dist/                         packaged Windows application
└── docs/                         bilingual guides and screenshots
```

## Quick start

### 1. Use the skill with an AI agent

Copy the repository folder (or the `SKILL.md`, `references/`, `assets/`, `scripts/` subset) into your agent's skills directory, for example `~/.workbuddy/skills/ansys-apdl-bridge-modeling/` or `.workbuddy/skills/` inside a project. The skill is self-describing through the YAML front matter in `SKILL.md`.

Typical requests:

- "Model this 3x30 m continuous box girder from the attached drawing and run a modal analysis."
- "Review this APDL file for errors before I submit it to the cluster."
- "My suspension bridge model sags 5 m and the modal analysis fails. What is wrong?"
- "Build a moving load influence line for a 20 m simply supported beam."

The agent is instructed to produce a BridgeSpec first, run the QA gate, choose an idealisation, adapt a verified template, lint the result and only then claim a solver run. Its final answer separates **Given / Assumed / Built / Verified / Not verified**.

### 2. Run the deterministic checks

```bash
# 1. check the bridge basis
python scripts/model_qa.py assets/schemas/bridge_spec.example.json --pretty

# 2. lint any APDL file (or every shipped template)
python scripts/apdl_guard.py my_model.inp
python scripts/apdl_guard.py --templates

# 3. generate a grillage model from a spec (SI units, single span)
python scripts/generate_bridge_model.py assets/schemas/bridge_spec.example.json -o out/model.inp --report out/model_report.json

# 4. lint, run ANSYS and write a verification record
python scripts/run_ansys_check.py out/model.inp --json out/model.verification.json --timeout 240
```

`run_ansys_check.py` looks for MAPDL at the path below. Override it with `--mapdl` or the `MAPDL_EXE` environment variable.

```
D:\software\installed_files\ANSYS 18.0\ANSYS Inc\v180\ANSYS\bin\winx64\MAPDL.exe
```

The scripts need Python 3.9+ and the standard library only. `tools/collect_sources.py` additionally needs `requests`.

### 3. Open the atlas

- **Windows executable**: run `dist/APDL-Bridge-Atlas-win32-x64/APDL-Bridge-Atlas.exe`. No installation, no network access, no console window.
- **From source**: `cd atlas && npm install && npm start`
- **In any browser**: open `atlas/index.html` directly. It works from `file://`.

Deep links are supported: `index.html?lang=zh#templates`, `index.html?node=pit:loop_index#graph`.

## Workflow the skill follows

```
drawing / text
      │
      ▼
BridgeSpec (JSON) ──► model_qa.py ──► errors block, warnings must be explained
      │
      ▼
idealisation choice + template selection (references 01, 03, 04)
      │
      ▼
APDL model ──► apdl_guard.py ──► run_ansys_check.py ──► verification record (SHA-256 bound)
      │
      ▼
report: Given / Assumed / Built / Verified / Not verified
```

### BridgeSpec

`assets/schemas/bridge_spec.example.json` is a complete 35 m five-girder example. A spec records units, typology, span layout, girder geometry, diaphragms, materials, supports, connections, loads, analysis requests, mesh and open items. The QA gate returns derived quantities so that hand calculations can be compared before any mesh exists:

```
section:  area 0.875 m2, centroid 1.0726 m, Iyy 0.26009 m4, Izz 0.23956 m4
self weight: 21,459.4 N/m per girder, 3,755,390.6 N total, 1,877,695.3 N per support line
span/depth ratio: 21.88
```

### Parametric generator

`scripts/generate_bridge_model.py` emits a single-span grillage in SI units that follows the verified template pattern:

- equivalent I-section with cubic `BEAM188` (`KEYOPT,1,3,3`)
- diaphragms at `count_per_span` stations that fall on nodes (the element count is adjusted and the adjustment is reported)
- support schemes `simple` (one fixed bearing), `spring` (three `COMBIN14` types per bearing, template 07 pattern) and `fixed`
- optional uniform additional dead load and point loads
- static extraction of midspan deflection, left/right reactions and volume, plus modal frequencies when requested
- a `--report` JSON with Given, Assumed and Open items

The generator refuses to run when the QA gate reports errors, when the family is not `grillage`, when the spec is multi-span or when the unit set is not SI. Other families are built by adapting the closest verified template and recording every deviation.

## Knowledge base

| Document | Content |
|---|---|
| `references/01_workflow_and_drawing_intake.md` | drawing intake table, unit conventions, BridgeSpec, idealisation selection, QA gate, parametric rules |
| `references/02_apdl_foundations.md` | batch syntax, parameters, conditionals, arrays, `*GET`, selection logic, units, coordinate systems, meshing, loads, solver basics |
| `references/03_elements_and_sections.md` | element selection matrix, BEAM188/189, SHELL181/281, SOLID185/186, LINK180, COMBIN14/39/40, MASS21, SURF154, contact, MPC184, sections, materials |
| `references/04_bridge_typologies.md` | modelling recipes for 15 bridge families: idealisation, nodes and elements, supports, checks, failure modes |
| `references/05_loads_analysis_fields.md` | static, modal, prestressed modal, buckling, harmonic, response spectrum, transient, moving load, thermal, prestress, staged construction, soil-structure interaction, wind, fatigue, model updating |
| `references/06_connections_bearings_boundaries.md` | bearings, diaphragms, bracing, cable anchors, tower-deck connection, joints, piers, foundations, `CP`/`CE`/`CERIG`/`MPC184`, mechanism checklist |
| `references/07_verification_and_pitfalls.md` | evidence levels, template results, benchmarks, error-to-cause table, verification procedure, pitfall catalogue |
| `references/08_command_cards.md` | verified command cards with field order and constraints |
| `references/09_evidence_and_sources.md` | how the bibliography was collected, what it covers and what it does not |

### Twenty failure modes that are actually encoded

Each pitfall below was observed during development, fixed, and is now covered by a linter rule, a generator guard or a verification check:

`/BATCH` not on line 1 · `*DO` index `J` breaking POST1 loops · `*GET,...,NODE,0` · `*CFOPEN` extension in the wrong field · `*VWRITE` inside an array loop · `ACEL` sign · a single linear `BEAM188` element 1.87x too flexible · `B`/`H` swapped in `SECTYPE,BEAM,RECT` · single spine without `ROTX` restraint · truss top system forming a `UZ` mechanism · suspension bridge without `NLGEOM` · `PSTRES` modal directly after `NLGEOM` static · `ANTYPE,BUCKLE` without a prestress pass · `COMBIN14` without `KEYOPT(2)` · `NUMMRG` before elements exist · `INT()` does not exist · floating-point division in index arithmetic (`NG/2 = 2.5` for five girders) · reactions read at an unconstrained node · bare `IF` parsed as a parameter · invented or release-specific commands.

## The 3D atlas

| | |
|---|---|
| ![Templates](docs/assets/atlas-templates.png) | ![Evidence library](docs/assets/atlas-evidence.png) |
| Verified template gallery with measured results | Evidence library with 6,678 searchable records |

Features:

- **3D knowledge graph** of 122 nodes and 309 typed links across 10 groups, rendered with three.js and an orbit camera. Group filter, search, neighbour highlighting, label density control, focus animation and auto-rotation.
- **Bilingual at every level**: labels, summaries, modelling notes, symptoms, fixes and the interface itself switch between English and Chinese. Every node also shows its Chinese title.
- **Node detail**: summary, modelling notes, pitfall symptom and fix, lint rule, measured ANSYS 18.0 results for templates, connections by relation type, source documents and matched bibliography.
- **Evidence library**: full-text search over titles, abstracts, authors, venues and DOIs; filters for record type, year, language and open access; 25 records per page.
- **Templates tab**: cards and a comparison table for the nine verified models.
- **Guide tab**: how the atlas relates to the skill and the solver.
- **Offline**: all data is bundled as JavaScript payloads; the desktop build only opens a browser for external source links.

![Chinese interface](docs/assets/atlas-graph-zh.png)

### Rebuild the atlas data

```bash
python tools/build_atlas_data.py          # knowledge_graph.json/.js + sources.js, deterministic 3D layout
```

The layout is deterministic (seeded): group clusters on a Fibonacci sphere followed by 260 force-refinement iterations. Edit the content in `tools/atlas_kg_*.py`.

### Package the desktop application

```bash
cd atlas
npm install
npm run package          # -> ../dist/APDL-Bridge-Atlas-win32-x64/
```

`npm run package` runs `atlas/electron/build.js`, which copies the Electron runtime already installed in `node_modules/electron/dist`, renames `electron.exe` to `APDL-Bridge-Atlas.exe` and places the atlas sources in `resources/app`. Once Electron is installed the packaging step needs no network access.

The smoke-test hook used for validation captures the real Electron window and DOM facts without changing normal behaviour:

```bash
ATLAS_SMOKE=smoke.json ATLAS_SHOT=shot.png npx electron .
```

If the environment defines `ELECTRON_RUN_AS_NODE=1`, unset it first so Electron starts as a desktop app rather than as plain Node.

On Windows the packaged executable is `dist/APDL-Bridge-Atlas-win32-x64/APDL-Bridge-Atlas.exe`.

## Evidence and limits

The bibliography was collected with `tools/collect_sources.py`:

- 50 targeted OpenAlex queries (200 records each, 6,609 kept after relevance filtering and DOI/OpenAlex-ID de-duplication)
- 45 Ansys official documentation entries
- 24 curated books, codes and manuals
- total 6,678 records: 4,674 with a DOI, 2,708 open access

Evidence levels used throughout the skill:

| Level | Meaning |
|---|---|
| E1 | executed in ANSYS 18.0 and parsed from the output file |
| E2 | Ansys official documentation |
| E3 | textbooks, codes and manuals |
| E4 | peer-reviewed or preprint metadata |
| E5 | open-access full text link |

**Limits.** The 6,678 records are metadata. They prove coverage and traceability, not that every paper was read in full. OpenAlex coverage of Chinese-language journals is partial. Verification is tied to ANSYS 18.0; newer releases accept some commands differently (for example `LINK180` areas through `SECTYPE,LINK` instead of real constants), and the command cards note where this is known. Eigenvalue buckling is an upper bound; a grillage or spine model is not evidence for local stress, fatigue or anchorage checks.

## Requirements

- Python 3.9+ (standard library; `requests` only for re-collecting sources)
- ANSYS Mechanical APDL 18.0 or later for solver runs (templates verified on 18.0)
- Node.js 18+ for rebuilding the atlas or repackaging the desktop application

## Documentation

- [English user guide](docs/USER_GUIDE_EN.md)
- [中文使用说明](docs/USER_GUIDE_zh-CN.md)
- [中文 README](README.zh-CN.md)

## License

MIT. See [LICENSE](LICENSE). Ansys and ANSYS Mechanical APDL are trademarks of Ansys, Inc.; this project is not affiliated with or endorsed by Ansys.
