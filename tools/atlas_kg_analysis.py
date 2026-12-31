"""Atlas knowledge-graph data: analysis types."""
from __future__ import annotations

from atlas_kg_model import L, N

NODES = []
EDGES = []


def add(node):
    NODES.append(node)
    return node["id"]


add(N("an:static", "analysis",
      "Linear static analysis", "线性静力分析",
      "The baseline load case: ANTYPE,STATIC with self weight through ACEL and the solved displacements and reactions checked against equilibrium.",
      "基线工况：ANTYPE,STATIC，自重通过 ACEL 施加，求解后把位移与反力同平衡条件核对。",
      "Every template starts with a static self-weight solve. The acceptance checks are simple and strong: sum of vertical reactions equals the total weight (within solver tolerance), deflections have the expected sign and order of magnitude, and the displaced shape matches the support conditions. A static run that violates global equilibrium is wrong regardless of how the contour plot looks.",
      "所有模板都从自重静力求解开始。验收检查简单而有力：竖向反力之和等于总重量（在求解容差内），挠度符号与量级合理，变形形状与支座条件一致。违反整体平衡的静力结果无论云图多漂亮都是错的。",
      ["references/05_loads_analysis_fields.md", "references/07_verification_and_pitfalls.md"], tags=["analysis", "static"]))

add(N("an:modal", "analysis",
      "Modal analysis", "模态分析",
      "ANTYPE,MODAL with MODOPT,LANB and MXPAND; extract frequencies and effective mass to identify the controlling modes.",
      "ANTYPE,MODAL 配合 MODOPT,LANB 与 MXPAND；提取频率与有效质量以识别控制模态。",
      "Use the Block Lanczos method (LANB) for small and medium models. Expand enough modes to cover at least 90 percent of the effective mass in the three translational directions. Template 03 extracted 20 modes and showed that mode 5 at 0.422 Hz was laterally dominated with 99.98 percent Z effective mass, which a three-mode check would have missed.",
      "中小模型用 Block Lanczos（LANB）。展开足够阶数，使三个平动方向的有效质量覆盖率至少达到 90%。模板 03 提取了 20 阶模态，发现第 5 阶 0.422 Hz 为横向主导模态，Z 向有效质量占 99.98%，只算三阶会漏掉这一关键模态。",
      ["references/05_loads_analysis_fields.md", "references/07_verification_and_pitfalls.md"],
      templates=["01_simply_supported_grillage", "02_continuous_box_girder_shell", "03_cable_stayed_bridge", "04_arch_bridge", "05_suspension_bridge", "06_truss_bridge", "07_elastomeric_bearing_springs"],
      tags=["analysis", "modal"]))

add(N("an:prestressed_modal", "analysis",
      "Prestressed modal analysis", "预应力模态分析",
      "A linear static pass with PSTRES,ON writes the stress state; ANTYPE,MODAL with PSTRES,ON then includes geometric stiffness.",
      "先做线性静态 PSTRES,ON 写入应力状态，再做 ANTYPE,MODAL 加 PSTRES,ON 计入几何刚度。",
      "Prestress changes the tangent stiffness: cables stiffen, compressed piers soften. In ANSYS 18.0, running modal analysis with PSTRES,ON directly after a NLGEOM,ON static step failed; a separate linear static pass with NLGEOM,OFF and PSTRES,ON was needed before the prestressed modal solve. The suspension template then produced non-zero frequencies of 0.173, 0.228 and 0.231 Hz.",
      "预应力改变切线刚度：受拉索变刚，受压墩变柔。ANSYS 18.0 中在 NLGEOM,ON 静力步之后直接做 PSTRES,ON 模态会报错；需要先做一次 NLGEOM,OFF 加 PSTRES,ON 的线性静态分析，再做预应力模态。悬索桥模板由此得到非零频率 0.173、0.228、0.231 Hz。",
      ["references/05_loads_analysis_fields.md", "references/07_verification_and_pitfalls.md"],
      templates=["05_suspension_bridge"], tags=["analysis", "modal", "prestress"],
      extra={"pitfall": "pit:pstres_nlgeom"}))

add(N("an:buckling", "analysis",
      "Eigenvalue buckling", "特征值屈曲",
      "ANTYPE,STATIC with PSTRES,ON first, then ANTYPE,BUCKLE with BUCOPT and MXPAND.",
      "先做 ANTYPE,STATIC 加 PSTRES,ON，再做 ANTYPE,BUCKLE，配合 BUCOPT 与 MXPAND。",
      "The static pass stores the stress stiffness in the .esav file; without it the buckling solve stops with an error. The verified pier template used BUCOPT,LANB,3 with a 1 MN reference load and returned a first factor of 16.3288, matching the Euler estimate of 16.34. Eigenvalue buckling is an upper bound and does not include imperfections or plasticity.",
      "静态步把应力刚度写入 .esav 文件；缺少这一步屈曲求解会直接报错。已验证的桥墩模板用 BUCOPT,LANB,3 与 1 MN 参考荷载，第一屈曲因子 16.3288，与 Euler 估算 16.34 一致。特征值屈曲是上限，不包含缺陷与塑性。",
      ["references/05_loads_analysis_fields.md", "references/07_verification_and_pitfalls.md"],
      templates=["08_pier_buckling"], tags=["analysis", "buckling", "stability"],
      extra={"pitfall": "pit:buckle_esav"}))

add(N("an:moving_load", "analysis",
      "Moving load and influence lines", "移动荷载与影响线",
      "A series of static load steps with FDELE,ALL,ALL between them; post-process each step with SET to build the influence line.",
      "用一系列静力荷载步，每步之间 FDELE,ALL,ALL 清除荷载；后处理用 SET 逐步提取以形成影响线。",
      "Template 09 places a 1 MN unit load at 21 positions on a 20 m simply supported beam, records the midspan deflection and left reaction, and writes them to CSV with *CFOPEN,*VWRITE,*CFCLOS. The peak deflection was 0.04673 m against an Euler-Bernoulli value of 0.04650 m, a 0.49 percent difference. The same loop structure extends to multi-lane, multi-axle vehicles by superposition.",
      "模板 09 在 20 m 简支梁上把 1 MN 单位荷载布置在 21 个位置，记录跨中挠度与左支座反力，并用 *CFOPEN、*VWRITE、*CFCLOS 写入 CSV。峰值挠度 0.04673 m，Euler-Bernoulli 解 0.04650 m，相差 0.49%。同一循环结构可通过叠加扩展到多车道、多轴车辆。",
      ["references/05_loads_analysis_fields.md"],
      templates=["09_moving_load_influence"], tags=["analysis", "moving-load", "influence-line"],
      extra={"pitfall": "pit:vwrite_loop"}))

add(N("an:harmonic", "analysis",
      "Harmonic response", "谐响应分析",
      "ANTYPE,HARMIC with HROPT, HARFRQ and DMPRAT for steady-state vibration under periodic excitation.",
      "ANTYPE,HARMIC 配合 HROPT、HARFRQ 与 DMPRAT，计算周期激励下的稳态振动。",
      "Use harmonic response for pedestrian excitation, vehicle-induced vibration and machine loads. Define the frequency range and number of points, the damping ratio and the excitation amplitude. A modal superposition harmonic analysis needs enough extracted modes to cover the excitation range.",
      "谐响应用于步行激励、车辆振动与机械荷载。需定义频率范围与点数、阻尼比与激励幅值。基于模态叠加的谐响应需要提取足够阶数覆盖激励频率范围。",
      ["references/05_loads_analysis_fields.md"], tags=["analysis", "dynamic", "harmonic"]))

add(N("an:response_spectrum", "analysis",
      "Response spectrum analysis", "反应谱分析",
      "ANTYPE,SPECTR with SPOPT and SV to combine modal maxima for seismic design.",
      "ANTYPE,SPECTR 配合 SPOPT 与 SV，对模态最大值组合进行抗震设计。",
      "A response spectrum analysis needs a modal solution, a design spectrum (SV or input table), a combination method (SRSS, CQC or group) and directional scaling. It gives peak demands, not time histories. For long-span or isolated bridges, a time-history analysis is preferred because spectrum combination loses phase information.",
      "反应谱分析需要模态解、设计谱（SV 或输入表）、组合方法（SRSS、CQC 或分组）与方向缩放。它给出峰值需求而非时程。大跨或隔震桥梁宜用时程分析，因为反应谱组合丢失相位信息。",
      ["references/05_loads_analysis_fields.md"], tags=["analysis", "seismic"]))

add(N("an:transient", "analysis",
      "Transient dynamic analysis", "瞬态动力分析",
      "ANTYPE,TRANS with time stepping for vehicle passage, earthquake time histories and impact.",
      "ANTYPE,TRANS 配合时间步进，用于车辆通过、地震时程与冲击。",
      "Full or reduced transient analysis integrates the equations of motion in time. Use consistent time steps tied to the highest mode of interest, Rayleigh damping, and a moving load implemented with F or ACEL in a *DO loop over load steps. Check that the time step resolves the highest frequency retained (at least 10 steps per period).",
      "完全法或缩减法瞬态分析在时域积分运动方程。时间步长应与关注的高阶模态匹配，定义 Rayleigh 阻尼，移动荷载用 *DO 循环在各荷载步施加 F 或 ACEL。确认时间步长足以分辨保留的最高频率（每周期至少 10 步）。",
      ["references/05_loads_analysis_fields.md"], tags=["analysis", "dynamic", "transient"]))

add(N("an:thermal", "analysis",
      "Thermal and temperature effects", "温度与热效应",
      "TUNIF, BF or TEMP with the thermal expansion coefficient MP,ALPX for uniform and gradient temperature cases.",
      "用 TUNIF、BF 或 TEMP 配合线膨胀系数 MP,ALPX 计算整体温差与梯度温差工况。",
      "Bridge temperature cases are usually uniform change (expansion) and vertical gradient (top-to-bottom difference). Uniform change tests whether the bearings allow expansion; a deck fixed at both ends develops axial force E*A*alpha*dT. Gradient temperature produces self-equilibrating bending and is applied as nodal or element temperatures through BF or TEMP.",
      "桥梁温度工况通常包括整体升降温（伸缩）与竖向梯度温差（顶底温差）。整体温差检验支座是否允许伸缩；两端固定的桥面会产生 E*A*alpha*dT 的轴力。梯度温差产生自平衡弯曲，用 BF 或 TEMP 施加节点或单元温度。",
      ["references/05_loads_analysis_fields.md"], tags=["analysis", "thermal"]))

add(N("an:nlgeom_contact", "analysis",
      "Geometric and material nonlinear analysis", "几何与材料非线性分析",
      "NLGEOM,ON with load stepping, automatic time stepping and convergence controls; contact and plasticity add further nonlinearity.",
      "NLGEOM,ON 配合荷载步、自动时间步与收敛控制；接触与塑性会进一步增加非线性。",
      "The suspension template shows why geometry matters: linear statics gave a 4.97 m sag, while NLGEOM,ON with NSUBST,20,100,10 and AUTOTS,ON gave 0.731 m. Nonlinear runs must report convergence: substep count, equilibrium iterations and whether the solution reached the full load. An unconverged result is not a result.",
      "悬索桥模板说明了几何非线性的必要性：线弹性静力给出 4.97 m 下挠，而 NLGEOM,ON 配合 NSUBST,20,100,10 与 AUTOTS,ON 得到 0.731 m。非线性计算必须报告收敛情况：子步数、平衡迭代次数以及是否达到满荷载。未收敛的结果不能作为结果。",
      ["references/05_loads_analysis_fields.md"], tags=["analysis", "nonlinear"]))

add(N("an:staged", "analysis",
      "Staged construction analysis", "施工阶段分析",
      "Activate and deactivate elements and loads by construction stage so that the structure carries each stage's load in its then-existing configuration.",
      "按施工阶段激活与杀死单元及荷载，使结构在当时的构形下承担该阶段荷载。",
      "Use element birth and death (EKILL/EALIVE) and stage-specific load cases. For composite bridges, the steel girder carries the wet concrete before the slab acts compositely. For prestressed bridges, tendon stressing and grouting are separate stages. Record which elements are active in each stage and verify a simple two-stage case against hand calculation first.",
      "用单元生死（EKILL/EALIVE）与分阶段荷载工况。组合梁桥中，混凝土硬化前由钢梁承担湿混凝土重量；预应力桥中张拉与灌浆是不同阶段。记录每个阶段激活的单元，并先用简单两阶段算例与手算核对。",
      ["references/05_loads_analysis_fields.md"], tags=["analysis", "construction", "staged"]))

add(N("an:ssi", "analysis",
      "Soil-structure interaction", "土-结构相互作用",
      "Replace the foundation by equivalent springs or a stiffness matrix and check the sensitivity of the global response.",
      "用等效弹簧或刚度矩阵代替基础，并检查整体响应对其的敏感性。",
      "For most bridge superstructure studies, a 6x6 stiffness matrix at each pier base is enough. Derive it from a pile-group model or a geotechnical report, not from intuition. Run a sensitivity case with stiffness scaled by 0.5 and 2.0 to see whether the design conclusion depends on the soil assumption.",
      "对多数桥梁上部结构研究，每个墩底一个 6×6 刚度矩阵已经足够。刚度应来自群桩模型或岩土报告，而非直觉。把刚度缩放 0.5 与 2.0 各算一次，检验设计结论是否依赖土体假定。",
      ["references/05_loads_analysis_fields.md", "references/06_connections_bearings_boundaries.md"], tags=["analysis", "soil"]))

add(N("an:wind", "analysis",
      "Wind and flutter", "风与颤振",
      "Static wind pressure, buffeting and flutter checks; aeroelastic effects matter for long-span flexible bridges.",
      "静风压、抖振与颤振验算；大跨柔性桥梁必须考虑气动弹性效应。",
      "For routine bridges, equivalent static wind pressure from SURF154 or nodal loads is enough. Long-span cable-stayed and suspension bridges need flutter and buffeting analysis with aerodynamic derivatives, usually in a specialised tool, and the APDL model supplies the modal properties. Do not claim flutter safety from a static wind load case.",
      "常规桥梁用 SURF154 或节点荷载施加等效静风压即可。大跨斜拉桥与悬索桥需要带气动导数的颤振与抖振分析，通常在专用软件中完成，APDL 模型提供模态特性。不能用静风荷载工况宣称颤振安全。",
      ["references/05_loads_analysis_fields.md"], tags=["analysis", "wind"]))

add(N("an:fatigue", "analysis",
      "Fatigue and hot-spot stress", "疲劳与热点应力",
      "Stress ranges from a refined local model at the detail, combined with a fatigue curve; never from a global beam model.",
      "在细节处用精细局部模型提取应力幅，再结合疲劳曲线评估；绝不能直接用整体梁模型。",
      "A grillage or spine model gives nominal member forces, not hot-spot stress. Build a shell or solid submodel of the welded or anchorage detail, drive it with global displacements or forces, and extract the stress range under the fatigue load spectrum. Mesh size at the hot spot must be documented because stress converges slowly.",
      "梁格或单脊梁模型给出的是名义构件内力，不是热点应力。需建立焊接或锚固细节的壳或实体子模型，用整体位移或力驱动，在疲劳荷载谱下提取应力幅。热点处网格尺寸必须记录，因为应力收敛较慢。",
      ["references/05_loads_analysis_fields.md"], tags=["analysis", "fatigue", "local"]))

add(N("an:model_updating", "analysis",
      "Model updating and monitoring", "模型修正与监测",
      "Adjust stiffness, mass and boundary parameters so that computed modal properties match measured ones.",
      "调整刚度、质量与边界参数，使计算模态特性与实测一致。",
      "Model updating starts from a verified baseline model and a sensitivity analysis. Update only parameters that have physical meaning (bearing stiffness, deck mass, boundary springs), keep the number of updated parameters well below the number of measured quantities, and report the updated values and their effect on the design quantities.",
      "模型修正从已验证的基准模型与灵敏度分析开始。只更新有物理意义的参数（支座刚度、桥面质量、边界弹簧），更新参数个数应远少于实测数量，并报告修正后的取值及其对设计量的影响。",
      ["references/05_loads_analysis_fields.md"], tags=["analysis", "updating", "monitoring"]))

EDGES += [
    L("an:static", "wf:qa_gate", "requires", "equilibrium check", "平衡校核"),
    L("an:static", "el:beam188", "links_to"),
    L("an:modal", "el:mass21", "links_to"),
    L("an:prestressed_modal", "an:static", "requires", "linear PSTRES pass", "线性预应力静力步"),
    L("an:prestressed_modal", "an:modal", "requires"),
    L("an:buckling", "an:static", "requires"),
    L("an:buckling", "pit:buckle_esav", "links_to"),
    L("an:moving_load", "an:static", "requires"),
    L("an:transient", "an:moving_load", "links_to", "time-domain counterpart", "时域对应"),
    L("an:response_spectrum", "an:modal", "requires"),
    L("an:harmonic", "an:modal", "requires"),
    L("an:nlgeom_contact", "an:static", "links_to"),
    L("an:staged", "an:nlgeom_contact", "links_to"),
    L("an:ssi", "comp:foundation_soil", "links_to"),
    L("an:thermal", "mat:concrete_elastic", "links_to"),
    L("an:wind", "el:surf154", "links_to"),
    L("an:fatigue", "wf:idealisation", "links_to", "needs a local submodel", "需要局部子模型"),
    L("an:model_updating", "an:modal", "requires"),
]
