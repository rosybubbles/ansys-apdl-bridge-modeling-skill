"""Atlas knowledge-graph data: verified pitfalls and verified templates."""
from __future__ import annotations

from atlas_kg_model import L, N

NODES = []
EDGES = []


def add(node):
    NODES.append(node)
    return node["id"]


def pit(pid, en, zh, sen, szh, den, dzh, sym_en, sym_zh, fix_en, fix_zh, guard="", refs=("references/07_verification_and_pitfalls.md",), tags=()):
    return add(N(pid, "pitfall", en, zh, sen, szh, den, dzh, list(refs), tags=["pitfall", *tags],
                 extra={"symptom": {"en": sym_en, "zh": sym_zh},
                        "fix": {"en": fix_en, "zh": fix_zh},
                        "guard": guard}))


# ---------------------------------------------------------------------------
# Pitfalls (each one was observed in a real ANSYS 18.0 run during development)
# ---------------------------------------------------------------------------
pit("pit:batch_first",
    "/BATCH must be the first line", "/BATCH 必须位于第一行",
    "ANSYS only honours batch mode when /BATCH is the first line of the input file.",
    "只有 /BATCH 位于输入文件第一行时 ANSYS 才进入批处理模式。",
    "A file that starts with a comment block and then /BATCH runs in interactive mode; the solver emits a warning that /BATCH was ignored, and in batch invocation the run can stall. The project puts /BATCH on line 1 and the header comment after it.",
    "文件以注释块开头、随后才写 /BATCH 时，求解器按交互模式处理并警告 /BATCH 被忽略，批处理调用下可能挂起。本项目把 /BATCH 放在第 1 行，说明注释放在其后。",
    "Warning that /BATCH is ignored, or a batch job that never returns.",
    "提示 /BATCH 被忽略，或批处理任务不返回。",
    "Move /BATCH to line 1 of the input file.",
    "把 /BATCH 移到输入文件第 1 行。",
    guard="G001", tags=["syntax"])

pit("pit:loop_index",
    "*DO index J breaks POST1 loops", "*DO 循环变量 J 在 POST1 中失效",
    "Using J as a *DO loop index made the loop execute only once in POST1.",
    "用 J 作为 *DO 循环变量时，POST1 中的循环只执行了一次。",
    "J is an APDL internal parameter. In the first grillage template a reaction-sum loop using J returned the reaction of one bearing instead of four, which silently broke the equilibrium check. The templates use II, JJ and KK for every loop index; K inside PREP7 worked in the suspension template but is avoided in POST1.",
    "J 是 APDL 内部参数。最初的梁格模板用 J 累加支座反力，结果只加了一个支座的反力，静默破坏了平衡校核。模板所有循环变量统一用 II、JJ、KK；悬索桥模板在 PREP7 中用 K 未出问题，但在 POST1 中仍避免使用。",
    "Loop body runs once; sums and arrays are wrong without any error message.",
    "循环体只执行一次；求和与数组结果错误，且没有任何报错。",
    "Rename loop indices to II, JJ, KK (never J, and avoid I and K in POST1).",
    "把循环变量改为 II、JJ、KK（不要用 J，POST1 中避免 I、K）。",
    guard="G021", tags=["syntax", "loop"])

pit("pit:get_node0",
    "*GET with NODE,0 is invalid", "*GET 使用 NODE,0 无效",
    "*GET,par,NODE,0,Item queries node 0, which does not exist.",
    "*GET,par,NODE,0,Item 查询的是并不存在的 0 号节点。",
    "The first attempt to read midspan deflection used *GET,UY_MID,NODE,0,U,Y and the solver reported 'Node 0 undefined'. Use the real node number computed from the mesh formula, or NODE(x,y,z) to select by coordinates, or a NSEL query followed by *GET,par,NODE,0,Item only after selecting exactly one node.",
    "最初读取跨中挠度时写成 *GET,UY_MID,NODE,0,U,Y，求解器报 Node 0 undefined。应使用由网格公式算出的真实节点号，或用 NODE(x,y,z) 按坐标取节点，或在 NSEL 只选中一个节点后再用 *GET,par,NODE,0,Item。",
    "Error 'Node 0 undefined' or a zero result for the requested quantity.",
    "报错 Node 0 undefined，或提取量为零。",
    "Compute the node id explicitly (NMID = 1 + NINT(0.5*(NG-1))*(NSEG+1) + NSEG/2).",
    "显式计算节点号（NMID = 1 + NINT(0.5*(NG-1))*(NSEG+1) + NSEG/2）。",
    guard="G025", tags=["post1"])

pit("pit:cfopen_ext",
    "*CFOPEN field order", "*CFOPEN 字段顺序",
    "*CFOPEN,Fname,Fext,Dir,Loc: the second field is the extension, the third is the directory.",
    "*CFOPEN,Fname,Fext,Dir,Loc：第二个字段是扩展名，第三个字段是目录。",
    "Writing *CFOPEN,influence_lines_csv,,csv opened a file named influence_lines_csv inside a folder called csv, and the expected output file never appeared. The correct call is *CFOPEN,influence_lines_csv,csv. Field order errors of this kind produce no solver error, only a missing output file.",
    "写成 *CFOPEN,influence_lines_csv,,csv 会在名为 csv 的文件夹下创建 influence_lines_csv，预期文件根本不出现。正确写法是 *CFOPEN,influence_lines_csv,csv。这类字段顺序错误不会产生求解器错误，只表现为输出文件缺失。",
    "The CSV/TXT file is not where expected, or no output file exists.",
    "CSV/TXT 文件不在预期位置，或根本没有输出文件。",
    "Put the extension in field 2: *CFOPEN,name,csv.",
    "扩展名放在第 2 字段：*CFOPEN,name,csv。",
    guard="G026", tags=["io"])

pit("pit:vwrite_loop",
    "*VWRITE inside an array loop", "在数组循环内使用 *VWRITE",
    "One *VWRITE writes the whole array; placing it inside a *DO over indices duplicates rows.",
    "*VWRITE 一次写出整个数组；放进按索引遍历的 *DO 中会产生重复行。",
    "The influence-line export first called *VWRITE,XPOS(1),DEFL(1),REAC(1) inside the loop that built the arrays, so every row was written repeatedly. Moving a single *VWRITE after the loop produced the expected 22 lines: header plus 21 load positions.",
    "影响线导出最初在构建数组的循环内调用 *VWRITE,XPOS(1),DEFL(1),REAC(1)，导致每一行被反复写出。把一次 *VWRITE 移到循环之后，得到预期的 22 行：表头加 21 个荷载位置。",
    "Output file has repeated rows or a row count that grows quadratically.",
    "输出文件出现重复行，或行数呈平方增长。",
    "Write once after the loop; the format line follows *VWRITE on the next line.",
    "循环结束后只写一次；格式行紧随 *VWRITE 的下一行。",
    guard="G032", tags=["io", "post1"])

pit("pit:acel_sign",
    "ACEL sign is opposite to gravity", "ACEL 符号与重力方向相反",
    "ANSYS body force is -rho*a, so with Y up the downward gravity load is ACEL,0,+9.81,0.",
    "ANSYS 体力为 -rho*a，Y 轴向上时向下的重力荷载应写 ACEL,0,+9.81,0。",
    "The first template used ACEL,0,-GRAV,0 and produced upward deflection and negative reactions. Equilibrium checks caught the sign immediately because the reaction sum had the wrong sign. In a modal analysis the same mistake applies a spurious preload, so ACEL,0,0,0 is issued before the modal solve.",
    "最初的模板用 ACEL,0,-GRAV,0，得到向上挠度和负反力。平衡校核因反力符号错误立刻发现问题。模态分析中同样的错误会施加虚假预载，因此模态求解前要写 ACEL,0,0,0。",
    "Deflection points upward, reactions are negative, or the structure 'hangs' from the supports.",
    "挠度向上、反力为负，或结构像是挂在支座下方。",
    "Use ACEL,0,+g,0 with Y up; reset ACEL,0,0,0 before modal.",
    "Y 向上时用 ACEL,0,+g,0；模态求解前重置为 ACEL,0,0,0。",
    guard="G031", tags=["load", "sign"])

pit("pit:beam_linear",
    "One linear BEAM188 element is too flexible", "单个线性 BEAM188 单元过柔",
    "KEYOPT(3)=0 with one element per member gives 1.87 times the Timoshenko deflection.",
    "KEYOPT(3)=0 且每个构件只用一个单元时，挠度约为 Timoshenko 解的 1.87 倍。",
    "A cantilever benchmark with a single linear BEAM188 element deflected 6.58e-6 m against the Timoshenko value of about 3.5e-6 m; with KEYOPT(3)=3 the result was 3.77e-6 m. The project templates set KEYOPT,1,3,3 and use 8 to 12 elements per span so that midspan bending is resolved.",
    "悬臂梁基准中单个线性 BEAM188 单元挠度 6.58e-6 m，而 Timoshenko 解约 3.5e-6 m；改用 KEYOPT(3)=3 后为 3.77e-6 m。项目模板统一设 KEYOPT,1,3,3，并每跨用 8 至 12 个单元以分辨跨中弯曲。",
    "Deflections several times larger than hand calculation, with no error or warning.",
    "挠度比手算大数倍，且没有错误或警告。",
    "Set KEYOPT,type,3,3 and use at least 8 elements per span (even count).",
    "设 KEYOPT,type,3,3，每跨至少 8 个单元且为偶数。",
    guard="", tags=["element", "accuracy"])

pit("pit:section_axis",
    "Section B and H swapped", "截面 B 与 H 写反",
    "For a horizontal beam, local y is vertical, so SECTYPE,BEAM,RECT takes depth first and width second.",
    "水平梁局部 y 轴竖直，因此 SECTYPE,BEAM,RECT 第一个参数是高度，第二个是宽度。",
    "With SECDATA,B,H interpreted as width-then-depth the beam bends about the weak axis and becomes an order of magnitude too flexible. The verified benchmark confirmed that SECDATA,depth,width reproduces the Timoshenko deflection. The same orientation logic applies to I-sections: W3 is the total depth.",
    "若把 SECDATA,B,H 理解为先宽后高，梁会绕弱轴弯曲，刚度差一个量级。基准验证确认 SECDATA,depth,width 才能得到 Timoshenko 挠度。工字形截面同理：W3 是总高。",
    "Deflection or frequency off by a large factor; stress pattern asymmetric in an unexpected way.",
    "挠度或频率偏差很大；应力分布出现异常的对称性。",
    "Enter depth first for horizontal members; plot the section with SECPLOT to confirm.",
    "水平构件先输入高度；用 SECPLOT 绘制截面确认方向。",
    guard="", tags=["section", "orientation"])

pit("pit:spine_torsion",
    "Single spine has no torsional restraint", "单脊梁模型缺少扭转约束",
    "A one-line beam with single-point supports has a free ROTX and produces a small pivot in ROTX.",
    "单线梁配合单点支座时 ROTX 自由，求解出现 ROTX 小主元。",
    "The influence-line beam model initially restrained only UY and UX, leaving ROTX unconstrained and the stiffness matrix singular. Adding ROTX restraints at the ends removed the small pivot. More generally, a spine model cannot represent torsion or load distribution: use a grillage with at least two girders when torsion matters.",
    "影响线梁模型最初只约束 UY 与 UX，ROTX 未约束导致刚度矩阵奇异。在两端增加 ROTX 约束后小主元消失。更一般地，单脊梁无法表达扭转与横向分布：涉及扭转时应使用至少两片主梁的梁格模型。",
    "Small equation solver pivot term in ROTX, or zero-frequency modes.",
    "出现 ROTX 小主元项，或零频模态。",
    "Restrain ROTX at supports or switch to a two-girder grillage; never claim torsional results from a spine.",
    "在支座处约束 ROTX，或改用两主梁梁格；不要用单脊梁给出扭转结果。",
    guard="", tags=["boundary", "torsion"])

pit("pit:truss_uz",
    "Truss top system is a mechanism", "桁架上平联形成机构",
    "Top lateral bracing that does not reach the supported bottom nodes leaves UZ as a mechanism.",
    "上平联未连接到受支承的下弦节点时，UZ 方向形成机构。",
    "The 80 m through-truss template had top X-bracing but no member tying the top chord to the bottom chord nodes, so the solver reported a small pivot in UZ. Adding end portal diagonals between top and bottom chord nodes completed the load path; the model then ran with zero errors and zero warnings.",
    "80 m 下承式桁架模板有上平联 X 支撑，但没有构件把上弦与下弦节点连接起来，求解器报 UZ 小主元。增加上下弦节点之间的端门架斜撑后传力路径闭合，模型以零错误零警告通过。",
    "Small pivot in UZ, or a zero-frequency lateral mode.",
    "UZ 小主元，或出现零频横向模态。",
    "Add end portal diagonals connecting top chord nodes to supported bottom chord nodes.",
    "增加连接上弦节点与受支承下弦节点的端门架斜撑。",
    guard="", tags=["stability", "truss"])

pit("pit:suspension_nlgeom",
    "Suspension bridge without NLGEOM", "悬索桥未开启几何非线性",
    "A straight-cable linear static solve of a flexible suspension system is meaningless: 4.97 m sag instead of 0.731 m.",
    "柔性悬索体系用直索线弹性静力求解没有意义：下挠 4.97 m，而正确结果为 0.731 m。",
    "Cables carry load only after stretching and changing geometry. The verified template turns on NLGEOM,ON, requests NSUBST,20,100,10 and AUTOTS,ON, and converges to 0.731 m midspan deflection and 0.0917 m tower-top movement. Cable stiffness and initial geometry must be realistic before nonlinear analysis is attempted.",
    "索只有在伸长与几何改变后才能承载。已验证模板开启 NLGEOM,ON，设置 NSUBST,20,100,10 与 AUTOTS,ON，收敛到跨中挠度 0.731 m、塔顶位移 0.0917 m。做非线性分析前，索刚度与初始几何必须合理。",
    "Metre-scale sag, or a linear solve that reports tension in only part of the cable system.",
    "出现米级下挠，或线弹性解中只有部分索受拉。",
    "Use NLGEOM,ON with load stepping and automatic time stepping; check convergence.",
    "使用 NLGEOM,ON 配合荷载步与自动时间步；检查收敛。",
    guard="", tags=["nonlinear", "cable"])

pit("pit:pstres_nlgeom",
    "PSTRES modal after NLGEOM static fails", "NLGEOM 静力后直接做 PSTRES 模态失败",
    "ANSYS 18.0 does not allow a prestressed modal solve directly after a NLGEOM,ON static step.",
    "ANSYS 18.0 不允许在 NLGEOM,ON 静力步之后直接做预应力模态。",
    "The suspension template failed when ANTYPE,MODAL with PSTRES,ON followed the nonlinear static solve. The fix was a separate linear static pass with NLGEOM,OFF and PSTRES,ON, followed by ANTYPE,MODAL with PSTRES,ON. The resulting first three frequencies were 0.173, 0.228 and 0.231 Hz.",
    "悬索桥模板在非线性静力之后直接进入 ANTYPE,MODAL 加 PSTRES,ON 时报错。解决方法是先做一次 NLGEOM,OFF 加 PSTRES,ON 的线性静态分析，再做 ANTYPE,MODAL 加 PSTRES,ON。由此得到前三阶频率 0.173、0.228、0.231 Hz。",
    "Error about the .esav file or inconsistent stress state when the modal solve starts.",
    "模态求解开始时出现关于 .esav 文件或应力状态不一致的错误。",
    "Insert a linear static PSTRES,ON pass with NLGEOM,OFF before the modal solve.",
    "在模态求解前插入一次 NLGEOM,OFF 加 PSTRES,ON 的线性静态分析。",
    guard="G034", tags=["modal", "nonlinear", "prestress"])

pit("pit:buckle_esav",
    "Buckling without a prestress pass", "屈曲分析缺少预应力步",
    "ANTYPE,BUCKLE reads the stress stiffness from the .esav file written by a prior PSTRES,ON static solve.",
    "ANTYPE,BUCKLE 从先前 PSTRES,ON 静力求解写出的 .esav 文件读取应力刚度。",
    "Calling ANTYPE,BUCKLE directly stopped with an error because no .esav existed. Adding ANTYPE,STATIC with PSTRES,ON and SOLVE produced a first buckling factor of 16.3288, matching the Euler estimate of 16.34 for the 30 m cantilever pier.",
    "直接调用 ANTYPE,BUCKLE 因缺少 .esav 而报错。增加 ANTYPE,STATIC、PSTRES,ON 与 SOLVE 后得到第一屈曲因子 16.3288，与 30 m 悬臂墩的 Euler 估算 16.34 一致。",
    "Error that the .esav file is missing when buckling starts.",
    "屈曲求解开始时提示缺少 .esav 文件。",
    "Run a static PSTRES,ON pass before ANTYPE,BUCKLE.",
    "在 ANTYPE,BUCKLE 之前先做静态 PSTRES,ON 分析。",
    guard="G030", tags=["buckling", "prestress"])

pit("pit:combin14_keyopt",
    "COMBIN14 default is not a single-DOF spring", "COMBIN14 默认不是单自由度弹簧",
    "KEYOPT(2)=0 is a longitudinal spring between two distinct nodes; a bearing at coincident nodes needs KEYOPT(2)=1, 2 or 3.",
    "KEYOPT(2)=0 是连接两个不同节点的纵向弹簧；重合节点处的支座需要 KEYOPT(2)=1、2 或 3。",
    "The bearing template defines three COMBIN14 types, one per DOF, each with KEYOPT(2) set to 1, 2 or 3 and KEYOPT(3)=0, with real constants K_H, K_V, K_T. The verified run gave a bearing settlement of 0.234 mm for a 1.872 MN total reaction, matching W/(4*K_V).",
    "支座模板定义了三个 COMBIN14 类型，每个对应一个自由度，KEYOPT(2) 分别取 1、2、3，KEYOPT(3)=0，实常数为 K_H、K_V、K_T。实测总反力 1.872 MN 时支座沉降 0.234 mm，与 W/(4*K_V) 一致。",
    "Bearing provides no stiffness in the intended direction, or couples two nodes incorrectly.",
    "支座在目标方向没有刚度，或错误地连接了两个节点。",
    "Define one element type per DOF with KEYOPT(2)=1/2/3 and KEYOPT(3)=0.",
    "每个自由度定义一个单元类型，设 KEYOPT(2)=1/2/3 与 KEYOPT(3)=0。",
    guard="G035", tags=["element", "bearing"])

pit("pit:nummrg_order",
    "NUMMRG before elements are created", "在单元创建前执行 NUMMRG",
    "NUMMRG,NODE renumbers nodes, so it must run after all elements exist and before any command that uses old node numbers.",
    "NUMMRG,NODE 会重新编号节点，必须在所有单元创建之后、任何依赖旧节点号的命令之前执行。",
    "The arch template merges coincident apex nodes created separately for the two arch ribs. Calling NUMMRG before creating the elements invalidated the node numbers used by later E commands. The working order is: create all nodes, create all elements, then NUMMRG,NODE, then supports and loads.",
    "拱桥模板中两片拱肋分别生成节点，需要在拱顶合并。若在创建单元前调用 NUMMRG，后续 E 命令使用的节点号全部失效。正确顺序是：先生成全部节点，再创建全部单元，然后 NUMMRG,NODE，最后施加支座与荷载。",
    "Elements connect the wrong nodes or reference missing nodes after a merge.",
    "合并后单元连到错误节点或引用不存在的节点。",
    "Move NUMMRG,NODE after element creation; do not reuse old node ids afterwards.",
    "把 NUMMRG,NODE 移到单元创建之后；之后不要复用旧节点号。",
    guard="G033", tags=["geometry", "numbering"])

pit("pit:int_function",
    "INT() does not exist in APDL", "APDL 中不存在 INT() 函数",
    "INT(x) is not an APDL function; ANSYS 18.0 reports 'No dimensions set for parameter= INT'.",
    "INT(x) 不是 APDL 函数；ANSYS 18.0 报 No dimensions set for parameter= INT。",
    "A rounding test with A=NINT(2.5), B=INT(2.5) produced two errors from the INT line. Use NINT(x) for rounding to nearest, or compute integer values outside APDL and write them as literals. The generator does index arithmetic in Python and emits explicit node ids where possible.",
    "取整测试 A=NINT(2.5)、B=INT(2.5) 中 INT 一行产生两个错误。四舍五入用 NINT(x)，或把整数计算放在 APDL 之外并直接写入字面值。生成器在 Python 中完成索引运算，尽可能直接输出节点号。",
    "Error 'No dimensions set for parameter= INT' and a failed parameter line.",
    "报错 No dimensions set for parameter= INT，参数行失效。",
    "Use NINT(x); avoid relying on APDL for integer bookkeeping.",
    "使用 NINT(x)；不要依赖 APDL 做整数运算。",
    guard="G028", tags=["syntax", "function"])

pit("pit:float_division",
    "APDL division is floating point", "APDL 除法为浮点运算",
    "NG/2 with NG=5 gives 2.5, so a node id built from it is not an integer.",
    "NG=5 时 NG/2 等于 2.5，用它计算节点号得到的不是整数。",
    "The generated five-girder model computed NMID = 1 + (NG/2)*(NSEG+1) + NSEG/2 = 39.5 and read node 40 instead of the middle girder midspan node 33, returning a deflection of exactly zero with no error. The fix uses NINT(0.5*(NG-1)) for the middle girder index. This class of bug is invisible in the solver log and must be caught by an expected-magnitude check.",
    "生成器输出的五主梁模型按 NMID = 1 + (NG/2)*(NSEG+1) + NSEG/2 算出 39.5，读到 40 号节点而不是中梁跨中 33 号节点，结果挠度恰为零且没有任何报错。修正方法是中梁索引用 NINT(0.5*(NG-1))。这类错误在求解日志中不可见，必须靠量级合理性检查发现。",
    "A result that is exactly zero or suspiciously round, with a clean solver log.",
    "结果恰为零或异常整齐，而求解日志干净。",
    "Use NINT() around index arithmetic, or compute indices outside APDL.",
    "在索引运算外使用 NINT()，或在 APDL 之外计算索引。",
    guard="", tags=["syntax", "integer"])

pit("pit:reaction_node",
    "Reactions are read at the constrained node", "反力必须在受约束节点上提取",
    "RF is available only at constrained nodes; the spring model constrains the base nodes, not the girder ends.",
    "RF 只在受约束节点上可得；弹簧模型约束的是底部节点而不是主梁端节点。",
    "The bearing template first read RF,FY at the girder end node above the spring and got an undefined value. Reactions belong to the fixed bottom nodes (27 to 30 in that model). After reading the correct nodes the sum matched the applied weight.",
    "支座模板最初在弹簧上方的主梁端节点读取 RF,FY，得到未定义值。反力属于固定的底部节点（该模型为 27 至 30 号）。改读正确节点后总和与外荷载一致。",
    "Undefined or zero reaction at a node that is not constrained.",
    "在未受约束的节点上得到未定义或零反力。",
    "Read RF at the fixed base nodes, or use the reaction of the constrained DOF.",
    "在固定底部节点读取 RF，或提取受约束自由度的反力。",
    guard="", tags=["post1", "support"])

pit("pit:bare_if",
    "Bare IF is a parameter, not a command", "裸 IF 是参数而不是命令",
    "APDL conditionals require *IF,Par,Op,Val,THEN; a bare IF(...) line is parsed as a parameter named IF.",
    "APDL 条件语句必须写成 *IF,Par,Op,Val,THEN；裸 IF(...) 会被解析为名为 IF 的参数。",
    "The arch template used 'IF (II.NE.NSEG/2) THEN' and the solver treated IF as a parameter, so the branch never behaved as intended. The corrected form is *IF,II,NE,NSEG/2,THEN with *ELSE and *ENDIF. The same applies to *ELSEIF, which also ends with THEN.",
    "拱桥模板写成 IF (II.NE.NSEG/2) THEN，求解器把 IF 当作参数，分支行为完全错误。正确形式是 *IF,II,NE,NSEG/2,THEN 配合 *ELSE 与 *ENDIF。*ELSEIF 同理，也以 THEN 结尾。",
    "Conditional branch ignored, or an unexpected parameter error.",
    "条件分支未生效，或出现意外的参数错误。",
    "Use *IF,Par,Op,Val,THEN ... *ELSE ... *ENDIF.",
    "使用 *IF,Par,Op,Val,THEN ... *ELSE ... *ENDIF。",
    guard="G024", tags=["syntax", "control"])

pit("pit:invented_command",
    "Invented or version-wrong commands", "杜撰命令或版本不符的命令",
    "A command that does not exist, or whose field order changed between releases, fails silently or stops the run.",
    "不存在的命令，或字段顺序随版本变化的命令，会静默出错或中止运行。",
    "The project keeps a list of commands verified for ANSYS 18.0 and flags anything outside it. Examples of release sensitivity: LINK180 takes area through R in 18.0 but through SECTYPE,LINK in newer releases; the COMBIN14 DOF is selected by KEYOPT(2), not by real constants. When in doubt, check the local Help for the installed release before adding a command to the cards.",
    "项目维护一份在 ANSYS 18.0 中验证过的命令清单，清单之外的命令一律标记。版本敏感的例子：LINK180 在 18.0 中用 R 定义面积，新版本用 SECTYPE,LINK；COMBIN14 的自由度由 KEYOPT(2) 选择而不是实常数。有疑问时先查本机版本帮助，再决定是否把命令加入卡片。",
    "Error 'unknown command', wrong field interpretation, or a model that runs but ignores a setting.",
    "报 unknown command，字段被错误解释，或模型能运行但忽略了某项设置。",
    "Use only commands in references/08_command_cards.md or verify in the local Help; record the release.",
    "只使用 references/08_command_cards.md 中的命令，或在本机帮助中核实，并记录版本。",
    guard="G040", tags=["syntax", "hallucination"])


# ---------------------------------------------------------------------------
# Verified templates
# ---------------------------------------------------------------------------
def tpl(tid, file, en, zh, sen, szh, den, dzh, results, analysis, refs):
    return add(N(tid, "template", en, zh, sen, szh, den, dzh, refs, templates=[file],
                 tags=["template", "verified"],
                 extra={"file": f"assets/templates/{file}.inp",
                        "verified": True,
                        "ansys_release": "18.0",
                        "results": results,
                        "analysis_types": analysis}))


tpl("tpl:01", "01_simply_supported_grillage",
    "01 Simply supported T-girder grillage", "01 简支 T 梁桥格栅模型",
    "4 BEAM188 girders, equivalent I-section, 3 diaphragm stations, simple bearings, static and modal.",
    "4 片 BEAM188 主梁、等效工字形截面、3 道横隔梁、简支支座、静力与模态。",
    "30 m span, 4 girders at 2.5 m, 12 elements per girder, cubic BEAM188. The run completed with 0 errors and 0 warnings. Midspan deflection 27.209 mm, volume 108.1875 m3, total reaction 2,653,298 N equal to the self weight, first three frequencies 2.759, 3.251 and 3.570 Hz.",
    "30 m 跨径、4 片主梁间距 2.5 m、每梁 12 个单元、三次 BEAM188。运行结果 0 错误 0 警告。跨中挠度 27.209 mm，体积 108.1875 m3，总反力 2,653,298 N 与自重一致，前三阶频率 2.759、3.251、3.570 Hz。",
    {"midspan_uy_mm": -27.209, "volume_m3": 108.1875, "total_reaction_N": 2653298.4, "freq_hz": [2.759, 3.251, 3.570]},
    ["static", "modal"], ["references/07_verification_and_pitfalls.md"])

tpl("tpl:02", "02_continuous_box_girder_shell",
    "02 Continuous box girder (shell)", "02 连续箱梁壳模型",
    "Three-span single-cell box: top slab, cantilevers, webs, bottom slab and end diaphragms in SHELL181.",
    "三跨单箱单室箱梁：顶板、悬臂板、腹板、底板与端横隔板，全部 SHELL181。",
    "Eight elements per span, supports at the bottom-slab web nodes, static plus modal. The run completed with 0 errors and 0 warnings. Midspan deflection of the centre span 3.395 mm, volume 720.48 m3, total reaction 17,669,772 N, first three frequencies 5.757, 8.017 and 9.535 Hz.",
    "每跨 8 个单元，支座设在底板腹板节点，静力加模态。运行 0 错误 0 警告。中跨跨中挠度 3.395 mm，体积 720.48 m3，总反力 17,669,772 N，前三阶频率 5.757、8.017、9.535 Hz。",
    {"midspan_uy_mm": -3.395, "volume_m3": 720.48, "total_reaction_N": 17669772.0, "freq_hz": [5.757, 8.017, 9.535]},
    ["static", "modal"], ["references/07_verification_and_pitfalls.md"])

tpl("tpl:03", "03_cable_stayed_bridge",
    "03 Single-pylon cable-stayed bridge", "03 单塔斜拉桥",
    "200 m deck, 65 m concrete tower, 8 LINK180 cables, 20 modes, cable forces extracted with ETABLE.",
    "200 m 桥面、65 m 混凝土桥塔、8 根 LINK180 斜拉索、20 阶模态，用 ETABLE 提取索力。",
    "Spine deck with 20 beam elements, fixed tower base, deck restrained in UY and UZ at the tower. The run completed with 0 errors and 0 warnings. Deck deflection 50 m from the tower 53.56 mm, tower-top UX 0.94 mm, all eight cables in tension between 316.8 and 800.2 kN, frequencies 0.107 to 1.634 Hz, mode 5 laterally dominated with 99.98 percent Z effective mass.",
    "单脊梁桥面 20 个梁单元，塔底固结，桥面在塔处约束 UY 与 UZ。运行 0 错误 0 警告。距塔 50 m 处桥面挠度 53.56 mm，塔顶 UX 0.94 mm，8 根索均为拉力，316.8 至 800.2 kN，频率 0.107 至 1.634 Hz，第 5 阶横向主导，Z 向有效质量 99.98%。",
    {"deck_uy_mm": -53.56, "tower_top_ux_mm": -0.94, "cable_force_kN": [316.8, 800.2], "freq_hz": [0.107, 1.634]},
    ["static", "modal"], ["references/07_verification_and_pitfalls.md"])

tpl("tpl:04", "04_arch_bridge",
    "04 Twin-rib arch bridge", "04 双肋拱桥",
    "100 m span, 20 m rise parabolic ribs, deck beams, spandrel columns, NUMMRG at the apex.",
    "100 m 跨径、20 m 矢高抛物线拱肋、桥面梁、拱上立柱，拱顶用 NUMMRG 合并。",
    "Four fixed springings, two ribs, edge beams, cross beams and spandrel columns. The run completed with 0 errors and 0 warnings. Apex deflection 2.233 mm, quarter-point 9.544 mm, volume 583.205 m3, total reaction 14,303,108 N, first three frequencies 0.394, 0.846 and 1.462 Hz.",
    "四个拱脚固结、双拱肋、边梁、横梁与拱上立柱。运行 0 错误 0 警告。拱顶挠度 2.233 mm，四分点 9.544 mm，体积 583.205 m3，总反力 14,303,108 N，前三阶频率 0.394、0.846、1.462 Hz。",
    {"apex_uy_mm": -2.233, "quarter_uy_mm": -9.544, "volume_m3": 583.205, "total_reaction_N": 14303108.0, "freq_hz": [0.394, 0.846, 1.462]},
    ["static", "modal"], ["references/07_verification_and_pitfalls.md"])

tpl("tpl:05", "05_suspension_bridge",
    "05 Three-span suspension bridge", "05 三跨悬索桥",
    "200 m main span plus two 60 m side spans, two cable planes, hangers, portal towers, NLGEOM and prestressed modal.",
    "200 m 主跨加两侧 60 m 边跨、两片主缆、吊杆、门式塔、几何非线性与预应力模态。",
    "Static with NLGEOM,ON, NSUBST,20,100,10 and AUTOTS,ON; prestressed modal through a separate linear static PSTRES pass. The run completed with 0 errors and 0 warnings. Midspan deflection 0.731 m, quarter-point 0.395 m, tower-top UX 0.0917 m, total reaction 228,023,873 N, first three frequencies 0.173, 0.228 and 0.231 Hz.",
    "静力用 NLGEOM,ON、NSUBST,20,100,10 与 AUTOTS,ON；预应力模态先做独立线性静态 PSTRES 步。运行 0 错误 0 警告。跨中挠度 0.731 m，四分点 0.395 m，塔顶 UX 0.0917 m，总反力 228,023,873 N，前三阶频率 0.173、0.228、0.231 Hz。",
    {"midspan_uy_m": -0.731, "quarter_uy_m": -0.395, "tower_top_ux_m": 0.0917, "total_reaction_N": 228023873.0, "freq_hz": [0.173, 0.228, 0.231]},
    ["static (NLGEOM)", "prestressed modal"], ["references/07_verification_and_pitfalls.md"])

tpl("tpl:06", "06_truss_bridge",
    "06 Through-truss bridge", "06 下承式钢桁架桥",
    "80 m simply supported truss, two planes, chords, verticals, diagonals, lateral bracing and end portal frames.",
    "80 m 简支桁架，两片平面，弦杆、竖杆、斜杆、平联与端门架。",
    "LINK180 members with real-constant areas, self weight plus 1 MN midspan load. The run completed with 0 errors and 0 warnings. Midspan deflection 82.60 mm, volume 12.0619 m3, total reaction 1,928,873 N equal to self weight plus the point load, first three frequencies 1.949, 3.168 and 4.164 Hz.",
    "LINK180 杆件用实常数定义面积，自重加 1 MN 跨中荷载。运行 0 错误 0 警告。跨中挠度 82.60 mm，体积 12.0619 m3，总反力 1,928,873 N 等于自重加集中荷载，前三阶频率 1.949、3.168、4.164 Hz。",
    {"midspan_uy_mm": -82.60, "volume_m3": 12.0619, "total_reaction_N": 1928873.0, "freq_hz": [1.949, 3.168, 4.164]},
    ["static", "modal"], ["references/07_verification_and_pitfalls.md"])

tpl("tpl:07", "07_elastomeric_bearing_springs",
    "07 Elastomeric bearing springs", "07 板式橡胶支座弹簧模型",
    "Two girders on four bearings, each bearing three coincident-node COMBIN14 springs for UX, UY and UZ.",
    "两片主梁、四个支座，每个支座用三个重合节点 COMBIN14 弹簧分别模拟 UX、UY、UZ。",
    "Real constants K_H = 2e7, K_V = 2e9 and K_T = 2e7 N/m, base nodes fixed. The run completed with 0 errors and 0 warnings. Midspan deflection 50.41 mm, bearing settlement 0.2340 mm, total reaction 1,872,174 N; the settlement matches W/(4*K_V). First three frequencies 2.563, 3.216 and 3.681 Hz.",
    "实常数 K_H = 2e7、K_V = 2e9、K_T = 2e7 N/m，底部节点固定。运行 0 错误 0 警告。跨中挠度 50.41 mm，支座沉降 0.2340 mm，总反力 1,872,174 N；沉降符合 W/(4*K_V)。前三阶频率 2.563、3.216、3.681 Hz。",
    {"midspan_uy_mm": -50.41, "bearing_uy_mm": -0.2340, "total_reaction_N": 1872174.0, "freq_hz": [2.563, 3.216, 3.681]},
    ["static", "modal"], ["references/07_verification_and_pitfalls.md"])

tpl("tpl:08", "08_pier_buckling",
    "08 Pier eigenvalue buckling", "08 桥墩特征值屈曲",
    "30 m cantilever pier, 1.2 m square concrete section, static PSTRES pass then ANTYPE,BUCKLE with a 1 MN reference load.",
    "30 m 悬臂墩、1.2 m 方形混凝土截面，先做静态 PSTRES 步，再以 1 MN 参考荷载做 ANTYPE,BUCKLE。",
    "The run completed with 0 errors and 0 warnings. First buckling factor 16.3288 against the Euler estimate of 16.34; the second factor is equal because of square-section symmetry. This is an eigenvalue upper bound: imperfections and material nonlinearity are not included.",
    "运行 0 错误 0 警告。第一屈曲因子 16.3288，Euler 估算 16.34；因方形截面对称，第二屈曲因子相同。该结果是特征值上限，不包含缺陷与材料非线性。",
    {"buckling_factor": [16.3288, 16.3288], "euler_estimate": 16.34},
    ["buckling"], ["references/07_verification_and_pitfalls.md"])

tpl("tpl:09", "09_moving_load_influence",
    "09 Moving load influence line", "09 移动荷载影响线",
    "20 m simply supported beam, 21 unit-load positions, per-step extraction of midspan deflection and left reaction, CSV export.",
    "20 m 简支梁、21 个单位荷载位置，逐步提取跨中挠度与左支座反力，导出 CSV。",
    "The run completed with 0 errors and 0 warnings. Peak midspan deflection 0.04673 m for a 1 MN unit load against the Euler-Bernoulli value of 0.04650 m (0.49 percent difference); the left reaction falls linearly from 1.0 MN to zero. The CSV has 22 lines: header plus 21 positions.",
    "运行 0 错误 0 警告。1 MN 单位荷载下峰值跨中挠度 0.04673 m，Euler-Bernoulli 解 0.04650 m，相差 0.49%；左支座反力从 1.0 MN 线性降至 0。CSV 共 22 行：表头加 21 个位置。",
    {"peak_defl_m": -0.04673, "euler_defl_m": -0.04650, "error_percent": 0.49, "csv_lines": 22},
    ["static (21 steps)", "influence line"], ["references/07_verification_and_pitfalls.md"])

EDGES += [
    L("pit:loop_index", "wf:apdl_guard", "mitigated_by", "rule G021", "规则 G021"),
    L("pit:get_node0", "wf:apdl_guard", "mitigated_by", "rule G025", "规则 G025"),
    L("pit:cfopen_ext", "wf:apdl_guard", "mitigated_by", "rule G026", "规则 G026"),
    L("pit:vwrite_loop", "wf:apdl_guard", "mitigated_by", "rule G032", "规则 G032"),
    L("pit:int_function", "wf:apdl_guard", "mitigated_by", "rule G028", "规则 G028"),
    L("pit:bare_if", "wf:apdl_guard", "mitigated_by", "rule G024", "规则 G024"),
    L("pit:invented_command", "wf:apdl_guard", "mitigated_by", "rule G040", "规则 G040"),
    L("pit:buckle_esav", "wf:apdl_guard", "mitigated_by", "rule G030", "规则 G030"),
    L("pit:batch_first", "wf:apdl_guard", "mitigated_by", "rule G001", "规则 G001"),
    L("pit:combin14_keyopt", "wf:apdl_guard", "mitigated_by", "rule G035", "规则 G035"),
    L("pit:pstres_nlgeom", "wf:apdl_guard", "mitigated_by", "rule G034", "规则 G034"),
    L("pit:nummrg_order", "wf:apdl_guard", "mitigated_by", "rule G033", "规则 G033"),
    L("pit:float_division", "wf:qa_gate", "mitigated_by", "caught by magnitude checks", "由量级校核发现"),
    L("pit:beam_linear", "el:beam188", "links_to"),
    L("pit:section_axis", "sec:orientation", "links_to"),
    L("pit:spine_torsion", "typ:grillage", "links_to"),
    L("pit:suspension_nlgeom", "an:nlgeom_contact", "links_to"),
    L("pit:truss_uz", "comp:bracing", "links_to"),
    L("pit:reaction_node", "comp:bearing_elastomeric", "links_to"),
    L("pit:acel_sign", "an:static", "links_to"),

    L("tpl:01", "an:static", "verified_by", "0 errors / 0 warnings", "0 错误 0 警告"),
    L("tpl:01", "an:modal", "verified_by"),
    L("tpl:02", "an:static", "verified_by"),
    L("tpl:02", "an:modal", "verified_by"),
    L("tpl:03", "an:static", "verified_by"),
    L("tpl:03", "an:modal", "verified_by"),
    L("tpl:04", "an:static", "verified_by"),
    L("tpl:04", "an:modal", "verified_by"),
    L("tpl:05", "an:nlgeom_contact", "verified_by"),
    L("tpl:05", "an:prestressed_modal", "verified_by"),
    L("tpl:06", "an:static", "verified_by"),
    L("tpl:06", "an:modal", "verified_by"),
    L("tpl:07", "an:static", "verified_by"),
    L("tpl:07", "an:modal", "verified_by"),
    L("tpl:08", "an:buckling", "verified_by"),
    L("tpl:09", "an:moving_load", "verified_by"),
    L("tpl:01", "references/07_verification_and_pitfalls.md", "documents"),
    L("tpl:02", "references/07_verification_and_pitfalls.md", "documents"),
    L("tpl:03", "references/07_verification_and_pitfalls.md", "documents"),
    L("tpl:04", "references/07_verification_and_pitfalls.md", "documents"),
    L("tpl:05", "references/07_verification_and_pitfalls.md", "documents"),
    L("tpl:06", "references/07_verification_and_pitfalls.md", "documents"),
    L("tpl:07", "references/07_verification_and_pitfalls.md", "documents"),
    L("tpl:08", "references/07_verification_and_pitfalls.md", "documents"),
    L("tpl:09", "references/07_verification_and_pitfalls.md", "documents"),
]
