# Changelog

## 1.0.0 - 2026-12-31

First public release.

### Skill

- `SKILL.md` with four modes (`new_model`, `review`, `debug`, `analysis`), BridgeSpec workflow, idealisation selection table, verified template table, mandatory APDL conventions and reporting rules.
- Nine reference documents covering drawing intake, APDL foundations, elements and sections, 15 bridge typologies, 15 analysis types, connections and bearings, verification and pitfalls, command cards and evidence.
- Twenty pitfalls observed in real ANSYS 18.0 runs, each with symptom, cause and fix.

### Verified templates and records

- Nine APDL templates executed in ANSYS 18.0 with 0 errors and 0 warnings: girder grillage, continuous box girder shell, cable-stayed bridge, arch bridge, suspension bridge (NLGEOM and prestressed modal), through-truss, elastomeric bearing springs, pier buckling, moving load influence line.
- Verification records bound to input SHA-256 (`verification/templates/`), solver logs (`verification/logs/`).

### Tools

- `scripts/model_qa.py`: BridgeSpec QA gate with derived section properties, self weight and support-line reaction.
- `scripts/apdl_guard.py`: static APDL linter with 20 rules and a verified command allow-list.
- `scripts/generate_bridge_model.py`: parametric single-span grillage generator (simple, spring, fixed bearings) with Given/Assumed/Open-items report.
- `scripts/run_ansys_check.py`: lint, batch solve, verification record.
- `tools/collect_sources.py`: OpenAlex plus curated bibliography collector.
- `tools/build_atlas_data.py`: knowledge graph builder with deterministic 3D layout.

### Atlas

- 122 nodes, 309 typed links, 10 groups, bilingual English/Chinese labels, summaries, notes, symptoms and fixes.
- Template gallery, evidence library (6,678 records, search and filters), usage guide.
- Electron desktop build for Windows: `dist/APDL-Bridge-Atlas-win32-x64/APDL-Bridge-Atlas.exe`.

### Documentation

- `README.md`, `README.zh-CN.md`, `docs/USER_GUIDE_EN.md`, `docs/USER_GUIDE_zh-CN.md` with screenshots.
- `verification/README.md` describing the verification record format.
