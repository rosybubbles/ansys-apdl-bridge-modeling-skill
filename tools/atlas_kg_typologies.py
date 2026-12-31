"""Atlas knowledge-graph data: bridge typologies."""
from __future__ import annotations

from atlas_kg_model import L, N

NODES = []
EDGES = []


def add(node):
    NODES.append(node)
    return node["id"]


add(N("typ:grillage", "typology",
      "Simply supported girder grillage", "简支多主梁梁格桥",
      "Multi-girder deck idealised as longitudinal BEAM188 girders tied by diaphragms, one fixed bearing and sliding bearings.",
      "多主梁桥面理想化为纵向 BEAM188 主梁加横隔梁，设一个固定支座与其余滑动支座。",
      "Each girder carries an equivalent I-section with the effective slab as top flange; diaphragms at both ends and midspan share the girder nodes. Supports restrain UY and UZ at every girder end with exactly one UX restraint. Verified results for the 30 m four-girder template: midspan deflection 27.209 mm, volume 108.1875 m3, total reaction 2.653 MN equal to the self weight, and the first three frequencies at 2.759, 3.251 and 3.570 Hz.",
      "每片主梁采用等效工字形截面，上翼缘为有效翼缘板；端部与跨中横隔梁与主梁共享节点。所有主梁端约束 UY、UZ，仅一处约束 UX。30 m 四主梁模板实测：跨中挠度 27.209 mm，体积 108.1875 m3，总反力 2.653 MN 与自重一致，前三阶频率 2.759、3.251、3.570 Hz。",
      ["references/04_bridge_typologies.md", "references/07_verification_and_pitfalls.md"],
      templates=["01_simply_supported_grillage"], tags=["typology", "beam", "grillage"]))

add(N("typ:continuous", "typology",
      "Continuous girder bridge", "连续梁桥",
      "One continuous girder line over several supports; hogging moments over piers make the support region the critical section.",
      "一根连续主梁跨越多个支座；墩顶负弯矩使支座区域成为控制截面。",
      "Model the girder as a single continuous BEAM188 line with supports at each span boundary: vertical and transverse restraints at every line, longitudinal fixity at one pier or a defined set. For box sections use a shell model if the pier-top diaphragm or negative-moment region needs stress detail. Shell template 02 is a three-span continuous box with 3.395 mm midspan deflection and 17.67 MN total reaction.",
      "主梁按一条连续 BEAM188 线建模，在各跨端点设支座：每条支承线约束竖向与横向，纵向固定设在一个墩或按设计指定。箱梁在墩顶横隔板或负弯矩区需要应力细节时应改用壳模型。壳模板 02 为三跨连续箱梁，跨中挠度 3.395 mm，总反力 17.67 MN。",
      ["references/04_bridge_typologies.md"],
      templates=["02_continuous_box_girder_shell"], tags=["typology", "continuous", "beam"]))

add(N("typ:slab", "typology",
      "Slab bridge", "板桥",
      "Solid or voided slab modelled with SHELL181 or SOLID185; short spans where load spread is two-dimensional.",
      "实心板或空心板用 SHELL181 或 SOLID185 建模；适用于荷载双向扩散的小跨径。",
      "For a voided slab, a grillage of equivalent beams along and across the span is efficient and accurate for global forces. For wheel-load spread, punching or local stress, use a shell or solid model with a patch load. Skewed slabs need the mesh aligned with the supports.",
      "空心板桥可用纵横向等效梁格，整体内力计算高效且准确。车轮扩散、冲切或局部应力则用壳或实体模型加局部面荷载。斜交板桥网格需与支座方向对齐。",
      ["references/04_bridge_typologies.md"], tags=["typology", "slab"]))

add(N("typ:box_shell", "typology",
      "Box girder, shell model", "箱梁壳模型",
      "Top slab, cantilevers, webs, bottom slab and diaphragms built from SHELL181 with one thickness per plate group.",
      "顶板、悬臂板、腹板、底板与横隔板用 SHELL181 建模，每组板一个厚度。",
      "Shell models capture distortion, shear lag, transverse bending of the slab and diaphragm stress that a single spine cannot. The verified three-span template uses eight elements per span, supports on the bottom-slab web nodes, and reports 5.757, 8.017 and 9.535 Hz for the first three modes. The same model cannot resolve anchorage or bearing local stress without a solid submodel.",
      "壳模型能捕捉单脊梁无法表达的结构畸变、剪力滞、顶板横向弯曲与横隔板应力。已验证的三跨模板每跨 8 个单元，支座设在底板腹板节点，前三阶频率 5.757、8.017、9.535 Hz。若不建实体子模型，同一模型无法给出锚固区或支座局部应力。",
      ["references/04_bridge_typologies.md", "references/03_elements_and_sections.md"],
      templates=["02_continuous_box_girder_shell"], tags=["typology", "box", "shell"]))

add(N("typ:composite", "typology",
      "Steel-concrete composite girder", "钢-混组合梁桥",
      "Steel beam with a concrete slab: shared nodes for full composite action, springs or contact for partial action.",
      "钢梁与混凝土板组合：完全组合时共享节点，部分组合时用弹簧或接触。",
      "For full composite action in a grillage, use an equivalent section or a steel beam plus slab shell with shared nodes. Stud slip, uplift and slab transverse cracking require interface springs or contact. Construction stages matter: the steel beam carries its own weight and wet concrete before the slab hardens.",
      "梁格中完全组合可用等效截面，或钢梁与板壳共享节点。栓钉滑移、抗拔与板横向开裂需要界面弹簧或接触。施工阶段不可忽略：在混凝土硬化前，钢梁承担自重与湿混凝土重量。",
      ["references/04_bridge_typologies.md", "references/05_loads_analysis_fields.md"], tags=["typology", "composite"]))

add(N("typ:truss", "typology",
      "Steel truss bridge", "钢桁架桥",
      "Two truss planes with chords, verticals and diagonals in LINK180, top lateral bracing and end portal frames.",
      "两片桁架平面用 LINK180 建弦杆、竖杆与斜杆，并设上平联与端门架。",
      "A truss is a pin-jointed idealisation, so LINK180 with real-constant areas is appropriate for global behaviour. The lateral system must connect the top chord to the supported bottom chord nodes, otherwise UZ is a mechanism. The verified 80 m through-truss template deflected 82.60 mm at midspan under self weight plus 1 MN, with a total reaction of 1.929 MN and first frequency 1.949 Hz.",
      "桁架按铰接理想化，整体受力用带实常数面积的 LINK180 即可。横向体系必须把上弦连接到受支承的下弦节点，否则 UZ 形成机构。已验证的 80 m 下承式桁架模板在自重加 1 MN 下跨中挠度 82.60 mm，总反力 1.929 MN，基频 1.949 Hz。",
      ["references/04_bridge_typologies.md", "references/06_connections_bearings_boundaries.md"],
      templates=["06_truss_bridge"], tags=["typology", "truss", "steel"]))

add(N("typ:arch", "typology",
      "Arch bridge", "拱桥",
      "Parabolic or catenary arch ribs, spandrel columns, deck beams and transverse bracing, with fixed arch springings.",
      "抛物线或悬链线拱肋、拱上立柱、桥面梁与横向支撑，拱脚固结。",
      "The verified 100 m span template has a 20 m rise parabolic arch, two ribs, deck edge beams, cross beams and spandrel columns; the arch apex nodes are merged with NUMMRG after element creation. Results: apex deflection 2.233 mm, quarter-point 9.544 mm, total reaction 14.303 MN. Arch buckling and out-of-plane stability usually govern long spans and need a separate PSTRES + BUCKLE pass.",
      "已验证的 100 m 跨模板采用 20 m 矢高抛物线拱、双拱肋、桥面边梁、横梁与拱上立柱；拱顶节点在单元创建后用 NUMMRG 合并。结果：拱顶挠度 2.233 mm，四分点 9.544 mm，总反力 14.303 MN。大跨拱桥通常由屈曲与面外稳定控制，需单独做 PSTRES 加 BUCKLE 分析。",
      ["references/04_bridge_typologies.md"],
      templates=["04_arch_bridge"], tags=["typology", "arch"]))

add(N("typ:cable_stayed", "typology",
      "Cable-stayed bridge", "斜拉桥",
      "Tower, continuous deck and fan or harp LINK180 cables; cable force is the primary output.",
      "桥塔、连续桥面与扇形或竖琴形 LINK180 斜拉索；索力是主要输出量。",
      "The verified 200 m template has a 65 m concrete tower, 20 deck beam elements, eight cables and a fixed tower base. Deck deflection 50 m from the tower was 53.56 mm, tower-top UX 0.94 mm, and all eight cables were in tension between 316.8 and 800.2 kN. Mode 5 at 0.422 Hz is laterally dominated with 99.98 percent Z effective mass, so lateral bracing and tower stiffness control the low modes.",
      "已验证的 200 m 模板包含 65 m 混凝土桥塔、20 个桥面梁单元、8 根斜拉索与固结塔底。距塔 50 m 处桥面挠度 53.56 mm，塔顶 UX 0.94 mm，8 根索均为拉力，约 316.8 至 800.2 kN。第 5 阶 0.422 Hz 为横向主导模态，Z 向有效质量占 99.98%，说明横向支撑与塔刚度控制低阶模态。",
      ["references/04_bridge_typologies.md"],
      templates=["03_cable_stayed_bridge"], tags=["typology", "cable-stayed"]))

add(N("typ:suspension", "typology",
      "Suspension bridge", "悬索桥",
      "Main cables, hangers, deck and portal towers; geometry nonlinearity is mandatory for the flexible system.",
      "主缆、吊杆、桥面与门式桥塔；柔性体系必须考虑几何非线性。",
      "Straight-cable linear statics gave a 4.97 m midspan sag, which is not physical for a tensioned cable system. With NLGEOM,ON, 20 substeps and automatic time stepping the verified 200 m main span template settled at 0.731 m midspan deflection, 0.395 m at quarter points and 0.0917 m tower-top movement, with 228.0 MN total reaction. Prestressed modal analysis then needs a separate linear static PSTRES pass.",
      "直索线弹性静力给出 4.97 m 跨中下挠，对张紧索体系并不符合实际。开启 NLGEOM,ON、20 个子步与自动时间步后，已验证的 200 m 主跨模板跨中挠度为 0.731 m，四分点 0.395 m，塔顶位移 0.0917 m，总反力 228.0 MN。预应力模态还需单独做一次线性静态 PSTRES 分析。",
      ["references/04_bridge_typologies.md", "references/05_loads_analysis_fields.md"],
      templates=["05_suspension_bridge"], tags=["typology", "suspension", "nonlinear"]))

add(N("typ:rigid_frame", "typology",
      "Rigid-frame bridge", "刚构桥",
      "Girder monolithic with piers; the pier-girder joint transmits moment and the frame action reduces midspan moment.",
      "主梁与桥墩整体连接；墩梁节点传递弯矩，框架作用减小跨中弯矩。",
      "Model girder and piers as continuous BEAM188 members with rigid joints at the pier tops. Continuous rigid-frame bridges are sensitive to temperature and shrinkage because the deck cannot expand freely; a fixed frame with long spans develops large axial forces. Pier section and height set the frame stiffness and must come from the drawing.",
      "主梁与桥墩按连续 BEAM188 构件建模，墩顶为刚性节点。连续刚构对温度与收缩敏感，因为桥面不能自由伸缩；大跨固结框架会产生很大轴力。墩身截面与高度决定框架刚度，必须取自图纸。",
      ["references/04_bridge_typologies.md"], tags=["typology", "rigid-frame"]))

add(N("typ:curved_skew", "typology",
      "Curved and skew bridges", "曲线与斜交桥",
      "Alignment curvature or support skew couples bending and torsion; the straight orthogonal templates do not apply.",
      "线形曲率或支座斜交使弯扭耦合；直线正交模板不适用。",
      "For a curved bridge, generate nodes along the alignment radius and orient each cross-section by its local tangent; a single straight spine is wrong. Skewed bridges need the bearing line rotated relative to the span, which changes the reaction distribution and produces large torsional moments at the obtuse corner. Shell models are preferred when skew exceeds about 20 degrees.",
      "曲线桥需按线形半径生成节点，并按局部切线方向设置每个截面方向；单根直线脊梁是错误的。斜交桥需把支座线相对跨径旋转，反力分布随之改变，钝角处产生较大扭矩。斜交角超过约 20 度时优先用壳模型。",
      ["references/04_bridge_typologies.md"], tags=["typology", "curved", "skew"]))

add(N("typ:railway", "typology",
      "Railway and high-speed railway bridges", "铁路与高速铁路桥",
      "Higher live load, stricter deflection and vibration limits, and track-structure interaction.",
      "活载更大、挠度与振动限值更严，并需考虑轨道-结构相互作用。",
      "Railway bridge models need the actual axle load arrangement, not an equivalent uniform load, when deflection or acceleration limits govern. Dynamic amplification, braking and derailment loads are separate cases. Stiffness rather than strength usually controls the design of high-speed railway bridges, so the model must get the pier and bearing stiffness right.",
      "当挠度或加速度限值控制设计时，铁路桥模型需要真实轴重布置而不是等效均布荷载。动力放大、制动与脱轨荷载是单独的工况。高速铁路桥通常由刚度而非强度控制，因此模型必须准确反映桥墩与支座刚度。",
      ["references/04_bridge_typologies.md", "references/05_loads_analysis_fields.md"], tags=["typology", "railway"]))

add(N("typ:pedestrian", "typology",
      "Pedestrian and long-span bridges", "人行桥与大跨桥梁",
      "Light and flexible: natural frequencies, walking excitation and lock-in vibrations govern.",
      "轻而柔：自振频率、步行激励与锁定振动控制设计。",
      "Pedestrian bridges need modal analysis first: vertical and lateral modes in the walking step frequency range (roughly 1.5-2.5 Hz) are the design drivers. Use MASS21 for railings and deck finishes, and a moving pedestrian load or harmonic excitation for the response. A static strength check alone says nothing about comfort.",
      "人行桥首先要做模态分析：落在步行步频范围（约 1.5 至 2.5 Hz）的竖向与横向模态是设计控制因素。护栏与铺装用 MASS21 计入，用移动步行荷载或谐波激励计算响应。仅做静力强度校核无法评价舒适度。",
      ["references/04_bridge_typologies.md", "references/05_loads_analysis_fields.md"], tags=["typology", "pedestrian", "dynamic"]))

add(N("typ:prestressed", "typology",
      "Prestressed concrete bridge", "预应力混凝土桥",
      "Prestress introduces an initial strain state that changes deflection, cracking and natural frequency.",
      "预应力引入初始应变状态，改变挠度、开裂与自振频率。",
      "For global models, prestress can be applied as equivalent loads or as LINK180 tendons with initial strain; the axial compression and camber must be checked against hand calculation. For local anchorage and deviator stress, use a solid submodel with PRETS179. Prestress effects must be included before modal analysis if the frequency shift matters.",
      "整体模型可用等效荷载或带初始应变的 LINK180 预应力筋；轴压与反拱应与手算核对。锚固区与转向块局部应力用带 PRETS179 的实体子模型。若频率变化不可忽略，模态分析前必须先计入预应力效应。",
      ["references/04_bridge_typologies.md", "references/05_loads_analysis_fields.md"], tags=["typology", "prestressed"]))

add(N("typ:pier_foundation", "typology",
      "Pier, tower and foundation", "桥墩、桥塔与基础",
      "Compression members whose stability and stiffness often govern the bridge; model with PSTRES and BUCKLE.",
      "以受压为主的构件，其稳定与刚度常控制全桥；用 PSTRES 加 BUCKLE 分析。",
      "A pier or tower is a cantilever or frame fixed at the base. Eigen-buckling requires a static PSTRES,ON pass first: the verified 30 m, 1.2 m square concrete pier gave a first buckling factor of 16.3288 under 1 MN, against the Euler estimate of 16.34, and the second factor was equal because of square-section symmetry. Foundation flexibility is added as springs or a stiffness matrix at the base.",
      "桥墩或桥塔是底部固结的悬臂或框架。特征值屈曲必须先做静态 PSTRES,ON：已验证的 30 m 高、1.2 m 方形混凝土墩在 1 MN 参考荷载下第一屈曲因子 16.3288，Euler 估算 16.34，因方形截面对称，第二屈曲因子相同。基础柔度以墩底弹簧或刚度矩阵加入。",
      ["references/04_bridge_typologies.md"],
      templates=["08_pier_buckling"], tags=["typology", "pier", "buckling"]))

EDGES += [
    L("typ:grillage", "el:beam188", "uses"),
    L("typ:grillage", "sec:beam_i", "uses"),
    L("typ:grillage", "sec:beam_rect", "uses"),
    L("typ:grillage", "comp:diaphragm", "uses"),
    L("typ:grillage", "comp:bearing_fixed", "uses"),
    L("typ:grillage", "wf:bridgespec", "requires"),
    L("typ:grillage", "wf:qa_gate", "requires"),
    L("typ:grillage", "tpl:01", "verified_by"),
    L("typ:grillage", "pit:acel_sign", "has_pitfall"),
    L("typ:grillage", "pit:section_axis", "has_pitfall"),
    L("typ:grillage", "pit:reaction_node", "has_pitfall"),

    L("typ:continuous", "el:beam188", "uses"),
    L("typ:continuous", "el:shell181", "uses", "for box sections", "箱梁时使用"),
    L("typ:continuous", "tpl:02", "verified_by"),
    L("typ:continuous", "pit:spine_torsion", "has_pitfall"),

    L("typ:slab", "el:shell181", "uses"),
    L("typ:slab", "el:solid185", "uses"),
    L("typ:slab", "el:surf154", "uses", "wheel patch load", "车轮局部荷载"),

    L("typ:box_shell", "el:shell181", "uses"),
    L("typ:box_shell", "el:shell281", "alternative_to", "higher accuracy", "更高精度"),
    L("typ:box_shell", "sec:shell_thick", "uses"),
    L("typ:box_shell", "tpl:02", "verified_by"),
    L("typ:box_shell", "wf:idealisation", "links_to"),

    L("typ:composite", "el:beam188", "uses"),
    L("typ:composite", "el:shell181", "uses"),
    L("typ:composite", "el:cp_ce", "uses", "full composite action", "完全组合作用"),
    L("typ:composite", "el:contact", "uses", "partial interaction", "部分组合"),
    L("typ:composite", "an:staged", "requires"),

    L("typ:truss", "el:link180", "uses"),
    L("typ:truss", "comp:bracing", "uses"),
    L("typ:truss", "tpl:06", "verified_by"),
    L("typ:truss", "pit:truss_uz", "has_pitfall"),

    L("typ:arch", "el:beam188", "uses"),
    L("typ:arch", "el:link180", "uses", "for pin-jointed ribs", "铰接拱肋时使用"),
    L("typ:arch", "tpl:04", "verified_by"),
    L("typ:arch", "pit:nummrg_order", "has_pitfall"),
    L("typ:arch", "an:buckling", "requires", "out-of-plane stability", "面外稳定"),

    L("typ:cable_stayed", "el:link180", "uses"),
    L("typ:cable_stayed", "el:beam188", "uses"),
    L("typ:cable_stayed", "comp:cable_anchor", "uses"),
    L("typ:cable_stayed", "comp:tower_deck", "uses"),
    L("typ:cable_stayed", "tpl:03", "verified_by"),
    L("typ:cable_stayed", "an:modal", "requires"),

    L("typ:suspension", "el:link180", "uses"),
    L("typ:suspension", "el:beam188", "uses"),
    L("typ:suspension", "tpl:05", "verified_by"),
    L("typ:suspension", "an:nlgeom_contact", "requires"),
    L("typ:suspension", "an:prestressed_modal", "requires"),
    L("typ:suspension", "pit:suspension_nlgeom", "has_pitfall"),
    L("typ:suspension", "pit:pstres_nlgeom", "has_pitfall"),

    L("typ:rigid_frame", "el:beam188", "uses"),
    L("typ:rigid_frame", "comp:pier_abutment", "uses"),
    L("typ:rigid_frame", "an:thermal", "requires", "temperature and shrinkage", "温度与收缩"),

    L("typ:curved_skew", "el:shell181", "uses"),
    L("typ:curved_skew", "el:beam188", "uses", "curved grillage", "曲线梁格"),
    L("typ:curved_skew", "pit:section_axis", "has_pitfall"),

    L("typ:railway", "an:moving_load", "requires"),
    L("typ:railway", "an:transient", "requires"),
    L("typ:railway", "el:mass21", "uses"),

    L("typ:pedestrian", "an:modal", "requires"),
    L("typ:pedestrian", "el:mass21", "uses"),
    L("typ:pedestrian", "an:harmonic", "requires"),

    L("typ:prestressed", "mat:prestress", "uses"),
    L("typ:prestressed", "el:link180", "uses", "tendons", "预应力筋"),
    L("typ:prestressed", "an:prestressed_modal", "requires"),

    L("typ:pier_foundation", "el:beam188", "uses"),
    L("typ:pier_foundation", "comp:foundation_soil", "uses"),
    L("typ:pier_foundation", "an:buckling", "requires"),
    L("typ:pier_foundation", "tpl:08", "verified_by"),
    L("typ:pier_foundation", "pit:buckle_esav", "has_pitfall"),
]
