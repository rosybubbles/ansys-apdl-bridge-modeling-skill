# 09. Evidence base and source catalogue

## 1. What is in the catalogue

The repository ships a searchable bibliography of **6,678 records**:

| Component | Records | Verification level | How it was obtained |
|---|---:|---|---|
| Scholarly literature | 6,609 | Metadata verified through OpenAlex; DOI where available | 50 targeted queries, 200 records per query, relevance gate, DOI/ID deduplication |
| ANSYS official documentation | 45 | Official Ansys Help pages (v252 URLs) | Command, element, theory, analysis guide, and verification example pages |
| Books, standards, and manuals | 24 | Curated bibliographic records with publisher/standard links | Classic FE/bridge texts and AASHTO/Eurocode/JTG/GB documents |

Of the scholarly records, **4,674 have a DOI** and **2,708 are open access** according to OpenAlex metadata. The catalogue is not limited to papers that mention "APDL" in the title: it covers bridge finite-element modelling, dynamic/modal/seismic/buckling/wind/thermal/staged analysis, cable and arch systems, bearings, soil-structure interaction, model updating, monitoring, damage, and related topics. This breadth is intentional: modelling knowledge is distributed across the bridge literature, not only in papers that name ANSYS.

Files:

- `sources/sources.jsonl` — full records, including abstracts reconstructed from OpenAlex where available.
- `sources/sources.csv` — spreadsheet-friendly.
- `sources/sources.bib` — BibTeX.
- `sources/sources.ris` — RIS.
- `sources/source_stats.json` — counts, queries, decades, sources.
- `atlas/data/sources.json` — compact records for the 3D atlas Evidence Library.
- `sources/cache/` — raw OpenAlex responses for audit and reproducibility.

## 2. How the literature was collected

`tools/collect_sources.py` runs 50 queries covering:

- APDL/ANSYS bridge modelling, parametric models, shell/beam/grillage idealisations.
- Bridge families: girder, box girder, composite, prestressed, truss, arch, cable-stayed, suspension, rigid frame, slab, skew/curved, railway, pedestrian, long-span.
- Actions and fields: moving load, vehicle-bridge interaction, modal/model updating, seismic, buckling, wind, thermal, staged construction, cable force, contact, fatigue, soil-structure interaction, flood/scour, construction, damage, monitoring, influence lines, high-speed rail, piles, piers, abutments, expansion joints.
- General APDL and element modelling.

Each query returns up to 200 records with title, authors, year, venue, DOI, citation count, open-access status, abstract, topic, and keywords. The relevance gate requires at least one bridge term and one modelling/analysis term in the title or abstract. Duplicate DOIs and duplicate OpenAlex IDs are removed. Records are not filtered by citation count, so recent and low-citation work is retained.

The collection is reproducible, subject to OpenAlex availability and rate limits. The script caches each response and does not download copyrighted full text.

## 3. Evidence levels

| Level | Meaning | Use in this skill |
|---|---|---|
| **E1: Solver-verified** | APDL executed in ANSYS 18.0 with zero errors/warnings and checked results | The nine templates and the command behaviours marked "verified" |
| **E2: Official documentation** | ANSYS Help command/element/theory pages, verification manual | Command syntax, KEYOPT meanings, element formulations, solver requirements |
| **E3: Curated textbook/standard** | Classic FE/bridge texts and design standards | Idealisation choices, design context, limitations |
| **E4: Peer-reviewed metadata** | Bibliographic record exists; abstract may be available; full text not necessarily read | Literature map, further reading, research leads |
| **E5: Open-access full text** | Full text accessible via OA link | Deeper reading when the link resolves; not redistributed here |

The 6,678 records are primarily E4/E5-level catalogue entries. The reference files in this skill are not a claim that every paper's full text was read. They integrate:

1. Behaviours directly observed in the nine ANSYS 18.0 runs.
2. Official ANSYS command/element documentation.
3. Established bridge/FE modelling practice from the curated texts and standards.
4. Patterns and topics visible in the literature catalogue (bridge families, analysis fields, element choices, monitoring/updating, etc.).

This distinction matters for honesty: "6,678 sources indexed" does not mean "6,678 full texts manually read". The catalogue is a research and retrieval instrument; the modelling rules are the verified, referenced subset.

## 4. Curated anchor references

These are the most useful starting points for the modelling rules in this skill. Full details are in `sources/sources.jsonl`.

### ANSYS official documentation

- *Mechanical APDL Command Reference* — field definitions for every command.
- *Mechanical APDL Element Reference* — BEAM188/189, SHELL181/281, SOLID185/186/187, LINK180, COMBIN14/39/40, MASS21, SURF154, TARGE170, CONTA174, MPC184, PRETS179.
- *Mechanical APDL Theory Reference* — Timoshenko beam, shell formulation, spring-damper matrices, element integration.
- *Modeling and Meshing Guide* — geometry, meshing, beam orientation, section meshing.
- *Structural Analysis Guide* — static, modal, buckling, spectrum, transient, nonlinear.
- *Basic Analysis Guide* — loads, solution controls, postprocessing.
- *Advanced Analysis Guide* — nonlinear, contact, substructuring, restart.
- *Material Reference* — elastic, plastic, concrete, creep, shrinkage, hyperelastic models.
- *Contact Technology Guide* — contact formulations, key options, real constants.
- Verification examples: VM53 (tensioned string), VM134 (BEAM188 plastic bending), VMR031 (SHELL181 layered shell), and others in the catalogue.

### Books

- Bathe, K.-J. *Finite Element Procedures*.
- Zienkiewicz, O. C., Taylor, R. L., Zhu, J. Z. *The Finite Element Method: Its Basis and Fundamentals*.
- Cook, R. D., Malkus, D. S., Plesha, M. E., Witt, R. J. *Concepts and Applications of Finite Element Analysis*.
- Hambly, E. C. *Bridge Deck Behaviour* — grillage and slab grillage idealisations.
- O'Brien, E. J., Keogh, D. L. *Bridge Deck Analysis*.
- Gimsing, N. J., Georgakis, C. T. *Cable Supported Bridges: Concept and Design*.
- Troitsky, M. S. *Cable-Stayed Bridges: Theory and Design*.
- Podolny, W., Scalzi, J. B. *Construction and Design of Cable-Stayed Bridges*.
- Priestley, M. J. N., Seible, F., Calvi, G. M. *Seismic Design and Retrofit of Bridges*.
- Chopra, A. K. *Dynamics of Structures*.
- Paz, M., Kim, Y. H. *Structural Dynamics: Theory and Computation*.

### Standards and manuals

- AASHTO LRFD Bridge Design Specifications; AASHTO Guide Specifications for LRFD Seismic Bridge Design.
- Eurocode 1 Part 2 (traffic loads on bridges); Eurocode 8 Part 2 (bridges).
- JTG D60-2015, JTG 3362-2018, JTG D64-2015, JTG/T 3360-01-2018, JTG/T 2231-01-2020.
- GB 50011-2010 (2016 edition).
- FHWA LRFD seismic analysis and design reference.

## 5. How to search the catalogue

### By keyword

```bash
python - <<'PY'
import json
rows = [json.loads(l) for l in open('sources/sources.jsonl', encoding='utf-8')]
q = 'cable-stayed'
hits = [r for r in rows if q in (r['title'] + ' ' + r.get('abstract','')).lower()]
hits.sort(key=lambda r: -(r.get('cited_by_count') or 0))
for r in hits[:20]:
    print(r['year'], r['cited_by_count'], r['title'][:100], r['doi'])
PY
```

### By field and bridge family

Use `sources.csv` in a spreadsheet and filter on `query`, `topic`, `year`, `is_oa`, `cited_by_count`. The `query` field records which of the 50 searches found the record.

### In the atlas

Open the Electron atlas (`dist/ANSYS_APDL_Bridge_Atlas-win32-x64/ANSYS_APDL_Bridge_Atlas.exe`), switch to the **Evidence** tab, and filter by keyword, year, open-access status, or source type. Clicking a record opens its DOI/landing page.

## 6. What the literature says about bridge modelling (synthesis)

The catalogue is broad, but several consistent themes appear across the bridge FE literature and are reflected in the reference files:

1. **Model choice follows the question.** Global girder bridges are usually grillage or spine models; box-girder distortion, shear lag, and diaphragm design use shell models; cable-stayed and suspension bridges use beam-link models with cable sag/nonlinearity; local bearing, anchorage, and fatigue questions use solid/shell submodels.
2. **Bearings and diaphragms dominate load distribution.** Many studies show that bearing stiffness, fixed/sliding layout, and diaphragm/cross-frame stiffness change girder forces and modal frequencies more than a modest mesh refinement.
3. **Cable structures are geometrically nonlinear.** Sag, stress stiffening, cable slackening, and pretension affect both static deflection and modal frequencies; linear cable models can produce zero-frequency modes or unrealistic sag.
4. **Model updating and monitoring connect models to reality.** Frequencies and mode shapes are sensitive to boundary conditions, composite action, and mass; updating only elastic modulus often compensates for the wrong bearing or diaphragm model.
5. **Seismic and wind problems need more than a fixed-base modal model.** Soil-structure interaction, isolation/contact, multi-support excitation, damping, and aerodynamic forces are separate modelling layers.
6. **Staged construction and prestress are path-dependent.** A one-step dead-load model cannot reproduce final cable forces or composite stress distribution.
7. **Verification is routinely under-reported.** Many papers report results without reaction equilibrium, mesh sensitivity, or independent benchmarks. This skill's verification gates are designed to fill that gap.

## 7. Limitations

- OpenAlex metadata can contain errors (author names, year, venue, DOI). The record is a lead, not a guarantee of content quality.
- Some records are conference papers, dissertations, preprints, or reports; their peer-review status varies.
- The relevance gate is keyword-based. It favours recall over precision; a record about a bridge and a numerical analysis may still be peripheral.
- Full texts are not redistributed. Open-access links are provided where OpenAlex reports them; access may change.
- Official Ansys Help URLs require an Ansys account or subscription for some pages. The catalogue provides the official URL, not a copied manual.
- Standards are copyrighted; the catalogue cites them and summarises modelling implications, not their full provisions.

## 8. Extending the catalogue

To add records:

1. Edit `QUERIES` or add a new collector in `tools/collect_sources.py`.
2. Re-run the collector; duplicates are removed by DOI/OpenAlex ID.
3. Rebuild the atlas data with `python tools/build_atlas_data.py`.
4. Re-run `scripts/model_qa.py` and the atlas build if the knowledge graph references new source topics.

Do not add fabricated records or unverified DOIs. A smaller verified catalogue is more useful than a larger invented one.
