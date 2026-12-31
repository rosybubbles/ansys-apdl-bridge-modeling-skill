"""Atlas knowledge-graph data: workflow, evidence, sections, materials, components, elements."""
from __future__ import annotations

from atlas_kg_model import L, N

NODES = []
EDGES = []


def add(node):
    NODES.append(node)
    return node["id"]


# ---------------------------------------------------------------------------
# Workflow and domain
# ---------------------------------------------------------------------------
add(N("domain:overview", "domain",
      "ANSYS APDL bridge modeling", "ANSYS APDL 桥梁建模",
      "An evidence-controlled workflow that turns a real bridge into a defensible APDL model.",
      "以证据约束的建模流程：把真实桥梁转化为可核查的 APDL 模型。",
      "The knowledge base covers twelve bridge families, fifteen analysis types, the verified element and section vocabulary, boundary-condition patterns, and twenty failure modes observed in real ANSYS 18.0 runs. Nine templates ship with solver logs; every claim about a template is traceable to an output file.",
      "知识库覆盖 12 类桥型、15 类分析、经核实的单元与截面用法、边界条件模式，以及在真实 ANSYS 18.0 运行中观察到的 20 个失效模式。9 个模板附带求解日志，关于模板的每一条结论都可追溯到输出文件。",
      ["SKILL.md"], tags=["root", "workflow"]))

add(N("wf:drawing_intake", "domain",
      "Drawing intake and unit conventions", "图纸读取与单位约定",
      "Extract every dimension into a table with a sheet reference before writing any APDL.",
      "写任何 APDL 之前，先把每个尺寸整理成带图号索引的表格。",
      "Record span layout, deck width, girder spacing and overhang, depth, flange and web sizes, diaphragm positions, bearing types and the reinforcement or tendon layout. Fix one coherent unit set (m, N, Pa, kg, s is the project default) and state it in the file header. If text and drawing conflict, stop and ask which governs.",
      "记录跨径布置、桥宽、主梁间距与外悬、梁高、翼缘与腹板尺寸、横隔板位置、支座类型及配筋或预应力布置。选定一套自洽单位（本项目默认 m、N、Pa、kg、s）并在文件头声明。文字与图纸冲突时停下来确认以哪个为准。",
      ["references/01_workflow_and_drawing_intake.md"], tags=["intake", "units"]))

add(N("wf:bridgespec", "domain",
      "BridgeSpec", "BridgeSpec 参数表",
      "A JSON description of the bridge basis: units, topology, sections, materials, supports, loads, analysis and open items.",
      "用 JSON 描述模型依据：单位、拓扑、截面、材料、支座、荷载、分析与未决项。",
      "BridgeSpec is the single source of truth between the drawing and the generator. assets/schemas/bridge_spec.example.json is the worked 35 m five-girder example. Missing values stay null and are listed under open_items; they are never filled silently.",
      "BridgeSpec 是图纸与生成器之间的唯一事实来源。assets/schemas/bridge_spec.example.json 是 35 m 五主梁的完整示例。缺失值保持 null 并列入 open_items，绝不静默填充。",
      ["references/01_workflow_and_drawing_intake.md", "assets/schemas/bridge_spec.example.json"],
      templates=[], tags=["spec", "json"], extra={"evidence": "schema v1.0"}))

add(N("wf:idealisation", "domain",
      "Idealisation selection", "模型理想化选择",
      "Pick the simplest model that can answer the question, and state what it cannot answer.",
      "选择能回答目标问题的最简模型，并写明它回答不了什么。",
      "Global girder forces and load distribution call for a grillage or spine model; box-girder distortion, shear lag and diaphragm stress call for shells; anchorage, wheel contact and local buckling call for solids or a submodel; cable sag and flexible suspension systems call for NLGEOM with LINK180.",
      "整体主梁内力与荷载横向分布用梁格或单脊梁；箱梁畸变、剪力滞、横隔板应力用壳模型；锚固区、车轮接触、局部屈曲用实体或子模型；索的垂度与柔性悬索体系用 NLGEOM 加 LINK180。",
      ["references/01_workflow_and_drawing_intake.md", "references/04_bridge_typologies.md"], tags=["strategy"]))

add(N("wf:qa_gate", "domain",
      "Deterministic QA gate", "确定性质量门",
      "scripts/model_qa.py checks unit coherence, geometry closure, section sanity, bearing consistency and material ranges before APDL exists.",
      "scripts/model_qa.py 在生成 APDL 之前检查单位自洽、几何闭合、截面合理、支座一致与材料范围。",
      "The gate returns error, warning and info findings plus derived quantities (section area, centroid, Iyy, Izz, self weight, span/depth ratio, support-line reaction). Any error blocks generation; every warning must be reviewed or explained.",
      "质量门输出 error、warning、info 三级结论，并给出派生量（截面面积、形心、Iyy、Izz、自重、跨高比、支座线反力）。出现 error 即阻止生成；每条 warning 都必须复核或说明。",
      ["references/01_workflow_and_drawing_intake.md", "scripts/model_qa.py"], tags=["tool", "qa"]))

add(N("wf:apdl_guard", "domain",
      "Static APDL linter", "APDL 静态检查器",
      "scripts/apdl_guard.py encodes the failure modes observed in real solver runs and runs in milliseconds.",
      "scripts/apdl_guard.py 把真实求解中观察到的失效模式编码为规则，毫秒级完成检查。",
      "Rules include /BATCH placement, bare IF, loop-index collisions, *GET NODE,0, *CFOPEN field order, *VWRITE inside loops, INT(), missing prestress before buckling, COMBIN14 KEYOPT(2), NUMMRG ordering and an allow-list of verified commands. A clean lint is necessary but never sufficient.",
      "规则包括 /BATCH 位置、裸 IF、循环变量冲突、*GET NODE,0、*CFOPEN 字段顺序、循环内 *VWRITE、INT()、屈曲缺少预应力、COMBIN14 的 KEYOPT(2)、NUMMRG 顺序，以及已验证命令白名单。静态检查通过只是必要条件，绝不充分。",
      ["references/07_verification_and_pitfalls.md", "scripts/apdl_guard.py"], tags=["tool", "lint"]))

add(N("wf:solver_check", "domain",
      "Solver verification", "求解器验证",
      "scripts/run_ansys_check.py lints, runs MAPDL in batch, and records a verification JSON bound to the file hash.",
      "scripts/run_ansys_check.py 先静态检查，再批处理运行 MAPDL，并生成与文件哈希绑定的验证 JSON。",
      "A file is reported verified only when the run completed, errors are zero and warnings are zero. The record stores the ANSYS executable, the lint result, parsed *STATUS parameters and the SHA-256 of the input. A transient licence failure is retried once before the model is blamed.",
      "只有运行完成、错误数为零且警告数为零才记为 verified。记录包含 ANSYS 可执行文件路径、静态检查结果、解析出的 *STATUS 参数与输入文件 SHA-256。瞬时许可证故障先重试一次，再怀疑模型。",
      ["references/07_verification_and_pitfalls.md", "scripts/run_ansys_check.py"], tags=["tool", "solver"]))

add(N("wf:report", "domain",
      "Verification-aware report", "区分证据状态的报告",
      "Every delivery separates Given, Assumed, Built, Verified and Not verified.",
      "每次交付都区分给定、假定、已建、已验证与未验证。",
      "Given comes from the drawing or user; Assumed lists every value the model needed but the input did not contain; Built describes elements, sections, supports and loads; Verified cites the solver log and the extracted quantities; Not verified names the physics the model does not represent.",
      "给定来自图纸或用户；假定列出模型需要但输入未提供的每个数值；已建描述单元、截面、支座与荷载；已验证引用求解日志与提取的物理量；未验证写明模型未表达的物理机制。",
      ["references/07_verification_and_pitfalls.md"], tags=["reporting"]))

add(N("wf:verification_levels", "domain",
      "Evidence levels E1-E5", "证据等级 E1-E5",
      "E1 solver run, E2 official documentation, E3 textbooks and standards, E4 peer-reviewed metadata, E5 open-access full text.",
      "E1 求解器实测，E2 官方文档，E3 教材与标准，E4 同行评议元数据，E5 开放获取全文。",
      "A statement carries the level of the evidence behind it. The 6,678 bibliographic records are E4/E5 index entries, not 6,678 papers read in full. A command card is E2 until a template run proves it E1 for the stated release.",
      "每条结论都标注其证据等级。6,678 条书目记录属于 E4/E5 索引条目，并不等于 6,678 篇论文已逐篇精读。命令卡片在被模板实测证明之前只是 E2，实测后才成为该版本下的 E1。",
      ["references/09_evidence_and_sources.md", "references/07_verification_and_pitfalls.md"], tags=["evidence", "reporting"]))

# ---------------------------------------------------------------------------
# Evidence
# ---------------------------------------------------------------------------
add(N("ev:openalex", "evidence",
      "OpenAlex literature index", "OpenAlex 文献索引",
      "6,609 peer-reviewed and preprint records collected with 50 targeted queries.",
      "通过 50 个定向查询采集的 6,609 条同行评议与预印本记录。",
      "Queries cover APDL, grillage, box girder, composite, prestressed, truss, arch, cable-stayed, suspension, rigid frame, slab, skew/curved, railway, moving load, modal, seismic, buckling, wind, thermal, staged construction, bearings, soil, fatigue, cable force, optimisation, contact, damage, monitoring and model updating. Records were filtered for bridge and modelling relevance and de-duplicated by DOI and OpenAlex ID.",
      "查询覆盖 APDL、梁格、箱梁、组合梁、预应力、桁架、拱、斜拉桥、悬索桥、刚构、板桥、斜交曲线、铁路、移动荷载、模态、抗震、屈曲、风、温度、施工阶段、支座、土、疲劳、索力、优化、接触、损伤、监测与模型修正。记录经过桥梁与建模相关性过滤，并按 DOI 与 OpenAlex ID 去重。",
      ["references/09_evidence_and_sources.md", "sources/source_stats.json"], tags=["bibliography"],
      extra={"stats": {"records": 6609, "with_doi": 4674, "open_access": 2708}}))

add(N("ev:ansys_docs", "evidence",
      "Ansys official documentation", "Ansys 官方文档",
      "45 entries pointing to the APDL Help: command reference, element reference, analysis guides and technology guides.",
      "45 条指向 APDL 帮助的条目：命令参考、单元参考、分析指南与技术指南。",
      "Official documentation is the authority on field order, KEYOPT meanings and release-specific behaviour. It outranks any textbook or paper when they disagree, and it is the only acceptable source for a command that is not in the verified cards.",
      "字段顺序、KEYOPT 含义与版本差异以官方文档为准。与教材或论文冲突时官方文档优先；对于未收录在已验证命令卡片中的命令，官方文档是唯一可接受的依据。",
      ["references/09_evidence_and_sources.md"], tags=["documentation"],
      extra={"stats": {"records": 45}}))

add(N("ev:books_standards", "evidence",
      "Books, standards and manuals", "书籍、标准与手册",
      "24 curated entries: design codes, bridge engineering textbooks and modelling manuals.",
      "24 条精选条目：设计规范、桥梁工程教材与建模手册。",
      "Covers concrete and steel design codes, bridge loading standards, structural dynamics texts and finite-element modelling guides. They anchor material values, load combinations and allowable stress checks.",
      "涵盖混凝土与钢结构设计规范、桥梁荷载标准、结构动力学教材与有限元建模指南，用于支撑材料取值、荷载组合与容许应力校核。",
      ["references/09_evidence_and_sources.md"], tags=["standards"],
      extra={"stats": {"records": 24}}))

add(N("ev:limits", "evidence",
      "What the catalogue is not", "文献目录的边界",
      "The catalogue proves coverage and traceability; it does not prove that every listed paper was read or validated.",
      "目录能证明覆盖面与可追溯性，但不能证明每篇文献都被阅读或验证过。",
      "Metadata quality varies by publisher, abstracts are sometimes missing and coverage of Chinese-language journals through OpenAlex is partial. Content claims in this knowledge base are therefore anchored to E1-E3 sources; E4/E5 entries are discovery aids.",
      "元数据质量因出版商而异，部分记录缺少摘要，OpenAlex 对中文期刊的覆盖并不完整。因此知识库中的技术结论锚定在 E1-E3 来源上，E4/E5 条目只作为检索线索。",
      ["references/09_evidence_and_sources.md"], tags=["limitations"]))

add(N("ev:bibliography", "evidence",
      "Bibliography exports", "书目导出",
      "sources.jsonl, CSV, BibTeX, RIS and a compact atlas/sources.json for the desktop library.",
      "sources.jsonl、CSV、BibTeX、RIS，以及供桌面文献库使用的精简版 atlas/sources.json。",
      "Every record has a stable uid (SRC-0001 ...), title, year, authors, venue, DOI when available, landing URL, open-access URL and a topic label. The Atlas evidence panel searches the compact file locally with no network access.",
      "每条记录都有稳定的 uid（SRC-0001 起）、标题、年份、作者、来源、可用时的 DOI、落地页 URL、开放获取 URL 与主题标签。Atlas 文献面板在本地搜索精简文件，无需联网。",
      ["references/09_evidence_and_sources.md", "sources/sources.bib"], tags=["bibliography", "formats"]))

# ---------------------------------------------------------------------------
# Sections
# ---------------------------------------------------------------------------
add(N("sec:beam_i", "section",
      "I-section (SECTYPE,BEAM,I)", "工字形截面（SECTYPE,BEAM,I）",
      "SECDATA takes six values: W1, W2, W3, t1, t2, t3.",
      "SECDATA 依次输入六个值：W1、W2、W3、t1、t2、t3。",
      "W1 and W2 are the bottom and top flange widths, W3 the total depth, t1 and t2 the flange thicknesses and t3 the web thickness. A T-girder with an effective slab is modelled as an equivalent I by setting the top flange to the effective slab width and thickness. BEAM188/189 use this section and ignore real constants.",
      "W1、W2 分别为下、上翼缘宽度，W3 为总高，t1、t2 为翼缘厚度，t3 为腹板厚度。带有效翼缘板的 T 梁可等效为工字形：上翼缘取有效板宽与板厚。BEAM188/189 使用该截面并忽略实常数。",
      ["references/03_elements_and_sections.md", "references/08_command_cards.md"],
      templates=["01_simply_supported_grillage", "07_elastomeric_bearing_springs"], tags=["section", "beam"]))

add(N("sec:beam_rect", "section",
      "Rectangular section (SECTYPE,BEAM,RECT)", "矩形截面（SECTYPE,BEAM,RECT）",
      "SECDATA,B,H where B is along local y and H along local z.",
      "SECDATA,B,H，其中 B 沿局部 y 轴，H 沿局部 z 轴。",
      "For a horizontal beam the element local y axis is vertical, so the first value is the vertical depth and the second is the transverse width. Swapping them is the classic cause of a beam that is ten times too flexible about the wrong axis. A single linear BEAM188 element was measured 1.87 times too flexible compared with the Timoshenko result.",
      "水平梁的单元局部 y 轴竖直，因此第一个值是竖向高度，第二个值是横向宽度。写反是梁绕错轴、刚度过小的典型原因。实测单个线性 BEAM188 单元的挠度约为 Timoshenko 解的 1.87 倍。",
      ["references/03_elements_and_sections.md"], tags=["section", "orientation"],
      extra={"pitfall": "pit:section_axis"}))

add(N("sec:shell_thick", "section",
      "Shell thickness (SECTYPE,SHELL)", "壳厚定义（SECTYPE,SHELL）",
      "SHELL181 takes thickness through SECTYPE,SHELL + SECDATA,t or through real constant R.",
      "SHELL181 的厚度可用 SECTYPE,SHELL 加 SECDATA,t 定义，也可用实常数 R 定义。",
      "The project templates use SECTYPE,SHELL,SECNUM and SECDATA,t so that each plate group (top slab, cantilever, web, bottom slab, diaphragm) has an explicit thickness. Shell section offset can place the midsurface at the top or bottom face when the drawing dimensions refer to faces.",
      "项目模板使用 SECTYPE,SHELL、SECNUM 与 SECDATA,t，使每组板（顶板、悬臂板、腹板、底板、横隔板）都有明确厚度。图纸尺寸若以板面为基准，可用壳截面偏置把中面移到相应位置。",
      ["references/03_elements_and_sections.md"],
      templates=["02_continuous_box_girder_shell"], tags=["section", "shell"]))

add(N("sec:equiv_section", "section",
      "Equivalent section", "等效截面",
      "A grillage girder is not the real T or box: it must match at least area and bending stiffness about both axes.",
      "梁格中的主梁不是真实 T 梁或箱梁：至少要同时匹配面积与两个方向的抗弯刚度。",
      "For a T-girder, set the I-section top flange to the effective slab width and the slab thickness, then check that the resulting area and Iyy match the hand calculation. The QA gate reports derived area, centroid, Iyy and Izz so the equivalent section can be compared against the drawing table.",
      "对 T 梁，把工字形上翼缘取为有效板宽与板厚，再核对所得面积与 Iyy 是否与手算一致。质量门会输出派生面积、形心、Iyy 与 Izz，便于与图纸截面表对照。",
      ["references/03_elements_and_sections.md", "references/04_bridge_typologies.md"], tags=["section", "grillage"]))

add(N("sec:orientation", "section",
      "Section axes and offsets", "截面局部轴与偏置",
      "Local axes decide which direction is the strong axis; SECOFFSET shifts the beam reference line.",
      "局部轴决定强轴方向；SECOFFSET 移动梁的参考线。",
      "BEAM188 local x runs along the element from node I to J, local y is perpendicular in the section plane and local z completes the frame. For horizontal members local y is vertical, so the section depth must be entered first. Offsets let the reference line sit at the centroid, top flange or slab mid-plane without changing the mesh.",
      "BEAM188 局部 x 由节点 I 指向 J，局部 y 在截面平面内与之垂直，局部 z 构成右手系。水平构件局部 y 竖直，因此截面高度必须先输入。偏置可让参考线位于形心、上翼缘或板中面，而无需改动网格。",
      ["references/03_elements_and_sections.md"], tags=["section", "orientation"]))

# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------
add(N("mat:concrete_elastic", "material",
      "Concrete, linear elastic", "混凝土线弹性",
      "MP,EX,1,E; MP,PRXY,1,nu; MP,DENS,1,rho with E = 3.45e10 Pa for C50.",
      "MP,EX,1,E；MP,PRXY,1,nu；MP,DENS,1,rho，C50 取 E = 3.45e10 Pa。",
      "Linear elastic concrete is the baseline for global static, modal and buckling checks. Density is required for self weight because ACEL uses mass. A thermal expansion coefficient is added with MP,ALPX when temperature loads are present. C50: E = 3.45e4 MPa, nu = 0.2, rho = 2500 kg/m3.",
      "线弹性混凝土是整体静力、模态与屈曲分析的基线。自重通过 ACEL 施加，因此必须定义密度。有温度荷载时用 MP,ALPX 补充线膨胀系数。C50：E = 3.45e4 MPa，nu = 0.2，rho = 2500 kg/m3。",
      ["references/03_elements_and_sections.md", "references/08_command_cards.md"], tags=["material", "concrete"]))

add(N("mat:steel", "material",
      "Structural steel", "结构钢",
      "E = 2.06e11 Pa, nu = 0.3, rho = 7850 kg/m3; yield and hardening only for nonlinear work.",
      "E = 2.06e11 Pa，nu = 0.3，rho = 7850 kg/m3；仅非线性分析才需要屈服与硬化参数。",
      "Use MP,EX and MP,PRXY for elastic truss, arch and cable-stayed models. For elastoplastic checks add TB,BISO or TB,MISO with the measured or code yield strength; for composite sections, either smeared material or separate beam and shell layers with shared nodes.",
      "弹性桁架、拱与斜拉桥模型用 MP,EX 与 MP,PRXY 即可。弹塑性校核再加 TB,BISO 或 TB,MISO 并输入实测或规范屈服强度；组合截面可用等效材料，也可用梁壳分层并共享节点。",
      ["references/03_elements_and_sections.md"], tags=["material", "steel"]))

add(N("mat:concrete_nonlinear", "material",
      "Concrete plasticity and cracking", "混凝土塑性开裂",
      "TB,CONCR with William-Warnke failure surface, TB,MISO or TB,DP for confined and nonlinear work.",
      "TB,CONCR 配合 William-Warnke 破坏面，或用 TB,MISO、TB,DP 处理约束混凝土与非线性问题。",
      "Nonlinear concrete is justified for ultimate capacity, local anchorage and contact problems, not for routine global design checks. It needs load stepping, convergence controls and a convergence study; an unconverged run is not a result. Use SOLID185/186 or layered SHELL181 with the material model.",
      "混凝土非线性适用于极限承载力、局部锚固与接触问题，不用于常规整体设计校核。它需要荷载步控制、收敛控制与网格收敛研究；未收敛的计算不构成结果。可配合 SOLID185/186 或分层 SHELL181 使用。",
      ["references/03_elements_and_sections.md", "references/05_loads_analysis_fields.md"], tags=["material", "nonlinear"]))

add(N("mat:prestress", "material",
      "Prestressing steel and tendon force", "预应力筋与张拉力",
      "Model tendons as LINK180 with initial strain, or as forces, or with PRETS179 on a cut mesh.",
      "预应力筋可用带初始应变的 LINK180、等效荷载，或在切分网格上用 PRETS179 模拟。",
      "For global prestress effects, equivalent loads or LINK180 with INISTATE/initial strain are sufficient. For local anchorage stress use SOLID with PRETS179 and a loaded tendon surface. Record the tendon force, area, E and the loss assumption; a missing loss statement makes the result meaningless.",
      "整体预应力效应可用等效荷载或带 INISTATE/初始应变的 LINK180。锚固区局部应力用 SOLID 加 PRETS179 与受载索面。必须记录张拉力、面积、弹性模量与损失假定；缺少损失说明的结果没有意义。",
      ["references/03_elements_and_sections.md", "references/05_loads_analysis_fields.md"], tags=["material", "prestress"]))

add(N("mat:rubber_damping", "material",
      "Bearing rubber and damping", "支座橡胶与阻尼",
      "Linear bearing stiffness for global models; hyperelastic or viscoelastic models only for local bearing checks.",
      "整体模型用支座线性刚度；仅局部支座分析才用超弹性或黏弹性模型。",
      "An elastomeric bearing in a global model is a set of springs: K_V = E_c*A/t, K_H = G*A/t, K_T similar. For seismic isolation, COMBIN40 or a bilinear idealisation captures yielding. Material damping is entered with DMPRAT or MDAMP; Rayleigh damping with ALPHAD and BETAD.",
      "整体模型中的板式橡胶支座用一组弹簧表示：K_V = E_c*A/t，K_H = G*A/t，K_T 类似。隔震分析可用 COMBIN40 或双线性模型表达屈服。材料阻尼用 DMPRAT 或 MDAMP；Rayleigh 阻尼用 ALPHAD 与 BETAD。",
      ["references/06_connections_bearings_boundaries.md"], tags=["material", "bearing", "damping"]))

# ---------------------------------------------------------------------------
# Components and boundaries
# ---------------------------------------------------------------------------
add(N("comp:bearing_fixed", "component",
      "Fixed bearing", "固定支座",
      "Restrains UY, UZ and UX at one girder end; all other bearings remain free in X.",
      "在某一主梁端约束 UY、UZ、UX；其余支座在 X 向自由。",
      "A simply supported grillage needs exactly one longitudinally fixed bearing to remove rigid-body motion in X. Fixing every bearing in X restrains thermal expansion and creates large artificial axial forces. In the verified template 01 girder 1 at x = 0 is fixed, the rest slide.",
      "简支梁格必须恰有一个纵向固定支座来消除 X 向刚体位移。若所有支座都约束 X，会约束温度伸缩并产生很大的虚假轴力。已验证的模板 01 中仅 1 号梁 x = 0 端固定，其余滑动。",
      ["references/06_connections_bearings_boundaries.md"],
      templates=["01_simply_supported_grillage"], tags=["support", "bearing"]))

add(N("comp:bearing_elastomeric", "component",
      "Elastomeric bearing springs", "板式橡胶支座弹簧",
      "Three coincident-node COMBIN14 springs per bearing: KEYOPT(2) = 1, 2, 3 for UX, UY, UZ.",
      "每个支座用三个重合节点的 COMBIN14 弹簧：KEYOPT(2) 分别为 1、2、3 对应 UX、UY、UZ。",
      "The bearing is split into horizontal, vertical and transverse stiffness with real constants K_H, K_V, K_T. Bottom nodes are fixed, top nodes are girder end nodes. The verified run gave a bearing settlement of 0.234 mm under a 1.87 MN total reaction, matching W/(4*K_V) for four bearings.",
      "支座分为水平、竖向与横向三个刚度，用实常数 K_H、K_V、K_T 定义。底部节点固定，顶部节点为主梁端节点。实测在 1.87 MN 总反力下支座沉降 0.234 mm，与四支座 W/(4*K_V) 一致。",
      ["references/06_connections_bearings_boundaries.md"],
      templates=["07_elastomeric_bearing_springs"], tags=["support", "bearing", "spring"]))

add(N("comp:diaphragm", "component",
      "Diaphragms and cross frames", "横隔板与横撑",
      "Transverse diaphragms transfer load between girders and restrain torsion; they are not optional in a grillage.",
      "横隔板在主梁之间传递荷载并约束扭转；在梁格模型中不是可选项。",
      "Model end diaphragms at both supports and intermediate diaphragms at midspan or third points with BEAM188 rectangular sections sharing the girder nodes. In truss and arch bridges the equivalent is the top lateral bracing plus end portal frames, which must connect the top system to the supported bottom nodes.",
      "在两端支座与跨中或三分点用 BEAM188 矩形截面横隔梁建模，并与主梁共享节点。桁架桥与拱桥中的对应构件是上平联加端门架，且必须把顶部体系连接到受支承的下部节点。",
      ["references/04_bridge_typologies.md", "references/06_connections_bearings_boundaries.md"],
      templates=["01_simply_supported_grillage", "06_truss_bridge"], tags=["component", "diaphragm"]))

add(N("comp:bracing", "component",
      "Lateral and portal bracing", "平联与门架支撑",
      "The top chord system needs a load path down to the supports; without it UZ becomes a mechanism.",
      "上弦体系需要传力路径通到支座；否则 UZ 方向形成机构。",
      "In the 80 m through-truss template the top lateral X-bracing existed but was not tied to the supported bottom chord nodes, and the solver reported a small pivot in UZ. Adding end portal diagonals connecting top and bottom chord nodes removed the mechanism and the model ran with zero warnings.",
      "在 80 m 下承式钢桁架模板中，顶部横向 X 支撑虽然存在，却没有与受支承的下弦节点连接，求解器报 UZ 小主元。增加连接上下弦节点的端门架斜撑后机构消除，模型零警告通过。",
      ["references/04_bridge_typologies.md", "references/06_connections_bearings_boundaries.md"],
      templates=["06_truss_bridge"], tags=["component", "bracing", "stability"],
      extra={"pitfall": "pit:truss_uz"}))

add(N("comp:cable_anchor", "component",
      "Cable and hanger anchors", "斜拉索与吊杆锚固",
      "LINK180 cables connect tower and deck nodes directly; anchors are the nodes where the link ends.",
      "LINK180 索单元直接连接塔与桥面节点；锚固点即索端节点。",
      "In a spine model the cable anchors at the deck centreline node, which introduces a small eccentricity error that is acceptable for global behaviour. In the 200 m cable-stayed template eight LINK180 cables all carried tension between 316.8 and 800.2 kN; cable force was extracted with ETABLE,SMISC,1 and PRETAB.",
      "在单脊梁模型中索锚固于桥面中心线节点，带来的小偏心误差对整体受力可以接受。200 m 斜拉桥模板中 8 根 LINK180 索均为拉力，约 316.8 至 800.2 kN；索力用 ETABLE,SMISC,1 与 PRETAB 提取。",
      ["references/04_bridge_typologies.md", "references/06_connections_bearings_boundaries.md"],
      templates=["03_cable_stayed_bridge", "05_suspension_bridge"], tags=["component", "cable"]))

add(N("comp:tower_deck", "component",
      "Tower-deck connection", "塔梁连接",
      "A cable-stayed deck is usually continuous past the tower with vertical and transverse restraint, not full fixity.",
      "斜拉桥桥面通常连续通过桥塔，在竖向与横向受约束，而不是完全固结。",
      "Model the tower as a fixed-base frame and the deck as a continuous beam. The deck is restrained vertically and transversely at the tower but free to rotate; longitudinal fixity is a design choice that changes the girder axial force. The verified template 03 fixes the tower base and supports the deck at the tower node in UY and UZ.",
      "桥塔按底部固结的框架建模，桥面按连续梁建模。桥面在塔处受竖向与横向约束但可转动；纵向是否固定是设计选择，直接影响主梁轴力。已验证的模板 03 固结塔底，并在塔处节点约束桥面 UY 与 UZ。",
      ["references/04_bridge_typologies.md", "references/06_connections_bearings_boundaries.md"],
      templates=["03_cable_stayed_bridge"], tags=["component", "cable-stayed"]))

add(N("comp:expansion_joint", "component",
      "Expansion joints", "伸缩缝",
      "Joints release longitudinal movement and sometimes rotation; model them as free or spring connections, never as continuous beams.",
      "伸缩缝释放纵向位移，有时也释放转角；应建为自由或弹簧连接，绝不能当成连续梁。",
      "A deck with two fixed piers and a continuous girder will develop large thermal forces. Represent each joint by the DOF it releases: usually UX free, UY and UZ restrained, ROT restrained or partially released. For vehicle load effects across the joint, a local solid or shell submodel is required.",
      "若连续梁有两个固定墩，温度作用下会产生很大内力。按伸缩缝实际释放的自由度建模：通常 UX 自由，UY、UZ 约束，转角约束或部分释放。跨缝车辆荷载效应需要局部实体或壳子模型。",
      ["references/06_connections_bearings_boundaries.md"], tags=["boundary", "joint"]))

add(N("comp:pier_abutment", "component",
      "Pier and abutment", "桥墩与桥台",
      "Piers are fixed-base frames or beams; their stiffness relative to the bearings decides how much longitudinal force they take.",
      "桥墩是底部固结的框架或梁；相对支座的刚度决定其分担多少纵向力。",
      "Model a cantilever pier with BEAM188, fixed at the base, with the cap beam connected at the top. Abutments are modelled as rigid or spring supports. The verified 30 m pier template buckled at a factor of 16.33 under 1 MN, against a Euler estimate of 16.34.",
      "悬臂墩用 BEAM188 建模、底部固结，顶部连接盖梁。桥台按刚性或弹簧支承建模。已验证的 30 m 桥墩模板在 1 MN 参考荷载下屈曲因子为 16.33，Euler 估算为 16.34。",
      ["references/04_bridge_typologies.md", "references/06_connections_bearings_boundaries.md"],
      templates=["08_pier_buckling"], tags=["component", "pier"]))

add(N("comp:foundation_soil", "component",
      "Foundation and soil-structure interaction", "基础与土-结构相互作用",
      "Pile groups and foundations become equivalent stiffness matrices or COMBIN14 springs at the pier base.",
      "群桩与基础在墩底等效为刚度矩阵或 COMBIN14 弹簧。",
      "A full soil model is rarely justified for a superstructure study. Use a 6x6 foundation stiffness matrix (CP, CE or MATRIX27) or three translational springs per pier base, and report where the stiffness came from. Soil springs change the longitudinal force split between piers and the fundamental frequency.",
      "对上部结构研究而言完整土体模型通常不必要。可采用 6×6 基础刚度矩阵（CP、CE 或 MATRIX27），或在每个墩底用三个平动弹簧，并说明刚度来源。土弹簧会改变墩间纵向力分配与结构基频。",
      ["references/05_loads_analysis_fields.md", "references/06_connections_bearings_boundaries.md"], tags=["component", "soil", "boundary"]))

# ---------------------------------------------------------------------------
# Elements
# ---------------------------------------------------------------------------
add(N("el:beam188", "element",
      "BEAM188", "BEAM188 梁单元",
      "3D Timoshenko beam, the default for girders, diaphragms, towers and truss chords in the templates.",
      "三维 Timoshenko 梁单元，是模板中主梁、横隔梁、桥塔与桁架弦杆的默认选择。",
      "KEYOPT(3) selects interpolation: 0 linear, 2 quadratic, 3 cubic. The verified templates use KEYOPT(3) = 3 because a single linear element was measured 1.87 times too flexible. BEAM188 takes its section from SECTYPE/SECDATA and ignores real constants. Shear deformation is included, which matters for deep concrete girders.",
      "KEYOPT(3) 选择插值阶次：0 线性、2 二次、3 三次。已验证模板统一使用 KEYOPT(3) = 3，因为实测单个线性单元挠度偏大 1.87 倍。BEAM188 通过 SECTYPE/SECDATA 定义截面并忽略实常数。它包含剪切变形，对深梁尤为重要。",
      ["references/03_elements_and_sections.md", "references/08_command_cards.md"],
      templates=["01_simply_supported_grillage", "03_cable_stayed_bridge", "04_arch_bridge", "06_truss_bridge", "08_pier_buckling", "09_moving_load_influence"],
      tags=["element", "beam"],
      extra={"pitfall": "pit:beam_linear"}))

add(N("el:beam189", "element",
      "BEAM189", "BEAM189 梁单元",
      "Quadratic 3-node beam, a drop-in alternative to BEAM188 for curved members and higher-order bending.",
      "二次三节点梁单元，可作为 BEAM188 的替代，适合曲线构件与更高阶弯曲。",
      "BEAM189 shares the SECTYPE/SECDATA interface with BEAM188 but uses three nodes per element, so mesh connectivity must include mid-side nodes. It is rarely needed for straight bridge girders with cubic BEAM188, and was not used in the verified templates.",
      "BEAM189 与 BEAM188 共用 SECTYPE/SECDATA 接口，但每个单元三个节点，网格连接必须包含中间节点。对采用三次插值 BEAM188 的直梁桥通常没有必要，已验证模板中未使用。",
      ["references/03_elements_and_sections.md"], tags=["element", "beam"]))

add(N("el:shell181", "element",
      "SHELL181", "SHELL181 壳单元",
      "4-node shell with membrane and bending behaviour, used for box-girder slabs, webs and diaphragms.",
      "四节点壳单元，兼具膜与弯曲行为，用于箱梁顶底板、腹板与横隔板。",
      "SHELL181 handles thin to moderately thick plates with linear or quadratic in-plane behaviour and supports layered composite sections. In template 02 each plate group has its own SECTYPE thickness. Mesh density must resolve the diaphragm and web panel; shell models are not a substitute for local solid checks at anchorages.",
      "SHELL181 适用于薄板到中等厚度板，可分层模拟复合材料。模板 02 中每组板使用独立的 SECTYPE 厚度。网格密度需能刻画横隔板与腹板区格；壳模型不能替代锚固区局部实体校核。",
      ["references/03_elements_and_sections.md"],
      templates=["02_continuous_box_girder_shell"], tags=["element", "shell"]))

add(N("el:shell281", "element",
      "SHELL281", "SHELL281 壳单元",
      "8-node quadratic shell for higher accuracy when bending gradients dominate.",
      "八节点二次壳单元，在弯曲梯度显著时精度更高。",
      "SHELL281 uses the same section definitions as SHELL181 with quadratic interpolation. Use it for thin cantilever slabs and shell buckling studies where SHELL181 would need a very fine mesh. It increases run time and requires matched mid-side nodes.",
      "SHELL281 使用与 SHELL181 相同的截面定义，但为二次插值。适用于薄悬臂板与壳屈曲研究，可避免 SHELL181 所需的极密网格。代价是计算时间增加，且需要匹配中间节点。",
      ["references/03_elements_and_sections.md"], tags=["element", "shell"]))

add(N("el:solid185", "element",
      "SOLID185", "SOLID185 实体单元",
      "8-node brick for local anchorage, bearing and contact submodels.",
      "八节点六面体单元，用于锚固区、支座与接触子模型。",
      "SOLID185 is the workhorse for local stress and contact. It needs a structured or swept mesh for accuracy, and a submodel is normally driven by displacements cut from the global model at the boundary. It is not efficient for whole-bridge models.",
      "SOLID185 是局部应力与接触分析的主力单元。为保证精度需要结构化或扫掠网格，通常作为子模型由整体模型边界位移驱动。用于全桥整体模型效率很低。",
      ["references/03_elements_and_sections.md"], tags=["element", "solid"]))

add(N("el:solid186", "element",
      "SOLID186", "SOLID186 实体单元",
      "20-node quadratic brick for bending-dominated local regions and stress concentration.",
      "二十节点二次六面体单元，适合弯曲主导的局部区域与应力集中。",
      "SOLID186 avoids shear locking in bending-dominated blocks where linear SOLID185 would need many layers through the thickness. Use it for bearing pads, anchorage zones and fatigue hot spots, with at least two quadratic elements through the thickness.",
      "在弯曲主导的块体中，线性 SOLID185 需要很多层网格才能避免剪切锁死，SOLID186 则不需要。用于支座、锚固区与疲劳热点时，厚度方向至少布置两个二次单元。",
      ["references/03_elements_and_sections.md"], tags=["element", "solid"]))

add(N("el:link180", "element",
      "LINK180", "LINK180 杆单元",
      "3D truss/cable element with tension-only option; used for cables, hangers and truss members.",
      "三维杆/索单元，可设受拉-only；用于斜拉索、吊杆与桁架杆件。",
      "In ANSYS 18.0 LINK180 takes its area through the real constant R,set,area; newer releases also accept SECTYPE,LINK with SECDATA,area. Set KEYOPT(3) = 0 for tension-only cables when slackening is possible. The templates use R,10,0.25*pi*d*d for cables and truss areas of 0.02-0.05 m2.",
      "ANSYS 18.0 中 LINK180 通过实常数 R,set,area 定义面积；较新版本也支持 SECTYPE,LINK 加 SECDATA,area。可能松弛的索应设 KEYOPT(3) = 0 为仅受拉。模板中斜拉索用 R,10,0.25*pi*d*d，桁架杆面积取 0.02 至 0.05 m2。",
      ["references/03_elements_and_sections.md", "references/08_command_cards.md"],
      templates=["03_cable_stayed_bridge", "05_suspension_bridge", "06_truss_bridge"], tags=["element", "link", "cable"]))

add(N("el:combin14", "element",
      "COMBIN14", "COMBIN14 弹簧单元",
      "Spring-damper element; at coincident nodes it needs KEYOPT(2) = 1, 2 or 3 for UX, UY or UZ.",
      "弹簧-阻尼单元；节点重合时需设 KEYOPT(2) = 1、2 或 3 分别对应 UX、UY、UZ。",
      "With the default KEYOPT(2) = 0 the element is a longitudinal spring between two distinct nodes, which is not what a bearing is. KEYOPT(3) = 0 selects translational DOF. One element type per DOF is needed because KEYOPT is per type; the templates define types 2, 3 and 4 for UX, UY and UZ.",
      "默认 KEYOPT(2) = 0 时它是连接两个不同节点的纵向弹簧，并不符合支座受力。KEYOPT(3) = 0 选择平动自由度。由于 KEYOPT 按单元类型设置，每个自由度需要一个类型；模板用 2、3、4 号类型分别对应 UX、UY、UZ。",
      ["references/03_elements_and_sections.md", "references/08_command_cards.md"],
      templates=["07_elastomeric_bearing_springs"], tags=["element", "spring", "bearing"],
      extra={"pitfall": "pit:combin14_keyopt"}))

add(N("el:combin39", "element",
      "COMBIN39", "COMBIN39 非线性弹簧",
      "Nonlinear force-deflection spring for bearing uplift, gap closure and bilinear isolation behaviour.",
      "非线性力-位移弹簧，用于支座抗拔、间隙闭合与双线性隔震。",
      "COMBIN39 takes a force-displacement curve through the real constant table with the displacement in the first field. A tension-only gap uses a zero-force branch for negative displacement and a steep branch for positive displacement. It is the standard way to model uplift and slackening without contact elements.",
      "COMBIN39 通过实常数表输入力-位移曲线，位移在第一个字段。仅受拉间隙可用负位移零力、正位移陡峭的分支。它是在不使用接触单元时模拟抗拔与松弛的标准方法。",
      ["references/03_elements_and_sections.md"], tags=["element", "spring", "nonlinear"]))

add(N("el:mass21", "element",
      "MASS21", "MASS21 质量单元",
      "Lumped mass for barriers, pavement, vehicles and non-structural components in dynamic models.",
      "集中质量单元，用于动力模型中的护栏、铺装、车辆与非结构构件。",
      "MASS21 adds translational and rotary mass at a node. It is used to include superimposed dead load in modal and seismic models without changing stiffness. Real constants define mass in each direction; rotary inertia is optional.",
      "MASS21 在节点上附加平动与转动质量，用于在不改变刚度的情况下把二期恒载计入模态与抗震模型。实常数定义各方向质量，转动惯量可选。",
      ["references/03_elements_and_sections.md", "references/05_loads_analysis_fields.md"], tags=["element", "mass", "dynamic"]))

add(N("el:surf154", "element",
      "SURF154", "SURF154 表面效应单元",
      "Surface element for pressure, wind and vehicle loads on arbitrary shell or solid faces.",
      "表面效应单元，用于在任意壳面或实体面上施加压力、风荷载与车辆荷载。",
      "SURF154 applies normal pressure, tangential traction and anisotropic wind pressure to the underlying solid or shell elements. In bridge work it is used for wind pressure distributions and for wheel patch loads when a shell deck is loaded over a small area.",
      "SURF154 可在下层实体或壳单元上施加法向压力、切向面力与各向异性风压。桥梁中用于风压分布，以及在小面积轮载作用于壳桥面时的加载。",
      ["references/03_elements_and_sections.md", "references/05_loads_analysis_fields.md"], tags=["element", "surface", "load"]))

add(N("el:contact", "element",
      "Contact pair (TARGE170 / CONTA174)", "接触对（TARGE170 / CONTA174）",
      "Surface-to-surface contact for bearing sliding, uplift, wheel contact and composite slip.",
      "面-面接触，用于支座滑动、抗拔、车轮接触与组合截面滑移。",
      "A contact pair needs a target surface, a contact surface, a normal stiffness, friction coefficient and a pinball radius. Contact is nonlinear and expensive; use it only where the mechanism matters. For linear global models, springs and coupled DOF are usually sufficient and more robust.",
      "接触对需要目标面、接触面、法向刚度、摩擦系数与 pinball 半径。接触是非线性且昂贵的，只在机制本身重要时使用。线弹性整体模型中弹簧与耦合自由度通常足够且更稳健。",
      ["references/03_elements_and_sections.md", "references/06_connections_bearings_boundaries.md"], tags=["element", "contact", "nonlinear"]))

add(N("el:mpc184", "element",
      "MPC184", "MPC184 多点约束单元",
      "Rigid link or joint element for large-rotation connections where CERIG is not valid.",
      "刚性连接或铰接单元，用于 CERIG 不再适用的大转动连接。",
      "MPC184 has rigid link, rigid beam, universal joint, hinge, slider and screw options. Use it instead of CERIG when the connection rotates significantly, for example a pin connection in a truss or an arch rib joint. It is a constraint element, so it does not add stiffness of its own.",
      "MPC184 提供刚性连接、刚性梁、万向节、铰、滑块与螺旋等选项。当连接转动较大（如桁架铰接或拱肋接头）时应替代 CERIG 使用。它是约束单元，本身不增加刚度。",
      ["references/06_connections_bearings_boundaries.md"], tags=["element", "constraint"]))

add(N("el:cerig", "element",
      "CERIG", "CERIG 刚性区域",
      "Rigid region tying a master node to slave nodes, valid for small rotations only.",
      "把主节点与从节点绑定为刚性区域，仅在小转动时有效。",
      "CERIG generates constraint equations that make the region rigid. It is convenient for connecting a beam node to a shell diaphragm or for spreading a bearing reaction over a plate. Under large rotations the small-rotation assumption is violated and MPC184 should be used instead.",
      "CERIG 生成使区域刚化的约束方程，便于把梁节点连接到壳横隔板，或把支座反力扩散到板上。大转动时小转动假定失效，应改用 MPC184。",
      ["references/06_connections_bearings_boundaries.md"], tags=["element", "constraint"]))

add(N("el:cp_ce", "element",
      "CP and CE constraints", "CP 与 CE 约束",
      "Coupled DOF and constraint equations for composite action, rigid links and foundation stiffness matrices.",
      "耦合自由度与约束方程，用于组合作用、刚性连接与基础刚度矩阵。",
      "CP couples selected DOF of several nodes into one; CE defines a linear relation between DOF. They are the lightest way to tie a slab to a girder or to impose a rigid diaphragm. Over-constraining (for example CP on all DOF at every bearing) makes a bridge artificially rigid and hides real behaviour.",
      "CP 把若干节点的指定自由度耦合为一个；CE 定义自由度之间的线性关系。它们是把板与梁连接或施加刚性横隔板的最轻量方式。过度约束（例如每个支座所有自由度都 CP）会让桥梁虚假刚化，掩盖真实受力。",
      ["references/06_connections_bearings_boundaries.md"], tags=["element", "constraint"]))

EDGES += [
    L("domain:overview", "wf:drawing_intake", "links_to"),
    L("domain:overview", "wf:bridgespec", "links_to"),
    L("domain:overview", "wf:idealisation", "links_to"),
    L("domain:overview", "wf:qa_gate", "links_to"),
    L("domain:overview", "wf:apdl_guard", "links_to"),
    L("domain:overview", "wf:solver_check", "links_to"),
    L("domain:overview", "wf:report", "links_to"),
    L("domain:overview", "wf:verification_levels", "links_to"),
    L("wf:drawing_intake", "wf:bridgespec", "links_to", "dimensions become spec fields", "尺寸整理为 spec 字段"),
    L("wf:bridgespec", "wf:qa_gate", "links_to", "checked by", "由质量门检查"),
    L("wf:bridgespec", "wf:idealisation", "links_to"),
    L("wf:apdl_guard", "wf:solver_check", "links_to", "lint before solve", "先静态检查再求解"),
    L("wf:solver_check", "wf:report", "links_to", "produces the Verified block", "产出已验证部分"),
    L("wf:verification_levels", "wf:report", "links_to"),
    L("wf:verification_levels", "ev:openalex", "supported_by"),
    L("wf:verification_levels", "ev:ansys_docs", "supported_by"),
    L("wf:verification_levels", "ev:books_standards", "supported_by"),
    L("ev:openalex", "ev:limits", "links_to", "scope and caveats", "覆盖范围与局限"),
    L("ev:bibliography", "ev:openalex", "links_to"),
    L("ev:ansys_docs", "el:beam188", "supported_by"),
    L("ev:ansys_docs", "el:shell181", "supported_by"),
    L("el:combin14", "comp:bearing_elastomeric", "links_to", "implements", "实现支座"),
    L("el:combin39", "comp:bearing_elastomeric", "alternative_to", "for uplift and nonlinear bearings", "用于抗拔与非线性支座"),
    L("el:mpc184", "el:cerig", "alternative_to", "large rotations", "大转动时替代"),
    L("el:cp_ce", "el:cerig", "alternative_to"),
    L("el:link180", "comp:cable_anchor", "links_to"),
    L("comp:diaphragm", "el:beam188", "uses"),
    L("comp:bracing", "el:link180", "uses"),
    L("comp:bearing_elastomeric", "el:combin14", "uses"),
    L("comp:pier_abutment", "el:beam188", "uses"),
    L("comp:foundation_soil", "el:combin14", "uses"),
    L("comp:foundation_soil", "el:cp_ce", "uses"),
    L("sec:beam_i", "el:beam188", "links_to"),
    L("sec:beam_rect", "el:beam188", "links_to"),
    L("sec:shell_thick", "el:shell181", "links_to"),
    L("sec:equiv_section", "sec:beam_i", "links_to"),
    L("sec:orientation", "sec:beam_rect", "links_to"),
    L("mat:concrete_elastic", "mat:concrete_nonlinear", "contrasts_with"),
    L("mat:rubber_damping", "comp:bearing_elastomeric", "links_to"),
    L("mat:prestress", "el:link180", "links_to"),
]
