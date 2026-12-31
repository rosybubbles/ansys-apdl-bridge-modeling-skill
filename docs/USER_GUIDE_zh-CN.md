# 使用说明 - ANSYS APDL 桥梁建模技能与知识图谱

本文档介绍安装、图谱界面、一个带真实输出的完整建模流程、脚本参考与故障排查。英文版见 [USER_GUIDE_EN.md](USER_GUIDE_EN.md)。

## 1. 你将得到什么

| 组成部分 | 路径 | 适用对象 |
|---|---|---|
| Agent 技能 | `SKILL.md`、`references/`、`assets/`、`scripts/` | 编写或审查 APDL 的 AI 智能体 |
| 已验证 APDL 模板 | `assets/templates/*.inp` | 需要可靠起点的工程师 |
| 确定性检查工具 | `scripts/*.py` | 希望在消耗求解时间之前先做检查的工程师 |
| 验证记录 | `verification/` | 需要确认“是否真的运行过”的审核者 |
| 3D 知识图谱 | `dist/APDL-Bridge-Atlas-win32-x64/APDL-Bridge-Atlas.exe` | 希望可视化浏览知识库的读者 |
| 文献库 | `sources/` | 需要查找文献与官方文档的研究者 |

## 2. 安装

### 2.1 Python 工具

Python 3.9 及以上即可，脚本只使用标准库。

```bash
cd ANSYS_skill
python scripts/model_qa.py assets/schemas/bridge_spec.example.json --pretty
```

如需重新采集文献，再安装 `requests`（`pip install requests`）。

### 2.2 在智能体中使用技能

把仓库复制到智能体使用的技能目录。以 WorkBuddy 为例，个人级目录为 `~/.workbuddy/skills/ansys-apdl-bridge-modeling/`，项目级目录为 `<项目>/.workbuddy/skills/ansys-apdl-bridge-modeling/`。技能通过 `SKILL.md` 的描述自动加载，并按需读取参考文档。

建模任务的最小集合：`SKILL.md`、`references/`、`assets/`、`scripts/`。需要回答文献问题时加入 `sources/`，需要指向图谱时加入 `atlas/`。

### 2.3 ANSYS MAPDL

模板在 ANSYS Mechanical APDL 18.0 中验证，默认路径为：

```
D:\software\installed_files\ANSYS 18.0\ANSYS Inc\v180\ANSYS\bin\winx64\MAPDL.exe
```

`scripts/run_ansys_check.py` 默认使用该路径。其他安装位置用 `--mapdl "C:/.../v231/ANSYS/bin/winx64/MAPDL.exe"` 指定，或设置环境变量 `MAPDL_EXE`。

### 2.4 知识图谱

- **可执行文件**：双击 `dist/APDL-Bridge-Atlas-win32-x64/APDL-Bridge-Atlas.exe`。无需安装、无控制台窗口；除点击外部文献链接外不发起任何网络请求。
- **源码运行**：`cd atlas && npm install && npm start`
- **浏览器打开**：直接打开 `atlas/index.html`。数据以 JavaScript 载荷随包提供，因此 `file://` 下也能正常工作。

## 3. 图谱详解

### 3.1 知识图谱

![知识图谱（英文界面）](../docs/assets/atlas-graph-en.png)

- **球体**是概念节点，按分组着色：工作流与领域、桥型、构件与边界、单元、截面、材料、分析类型、已验证坑点、已验证模板、证据与文献。
- **连线**是带类型的关系：使用、需要、由…验证、已知坑点、由…规避、记载于、可替代、证据来源、对比、相关。
- **左侧面板**：开关分组；跨中英文标签、摘要、标签与文件路径搜索；匹配节点列在分组下方。
- **详情面板**：选中节点的中英文标题与摘要、建模要点；坑点节点显示“现象 / 修正”以及拦截它的检查规则；模板节点显示 ANSYS 18.0 实测结果与 APDL 文件路径。关联节点按方向与关系分组，相关文献列出匹配记录，来源文档可点击跳转。
- **工具栏**（画布右上）：聚焦选中节点、切换标签密度（邻接 / 全部 / 仅选中）、自动旋转开关、重置视角。
- **键鼠操作**：左键拖动旋转，滚轮缩放，右键拖动平移，单击选中，双击拉近。`/` 聚焦搜索框，`Enter` 跳到第一条结果，`Esc` 清除选择。

深链接：`index.html?lang=zh#templates`、`index.html?lang=en&node=pit:loop_index#graph`。

### 3.2 阅读一个坑点节点

![坑点节点](../docs/assets/atlas-node-pitfall.png)

节点“*DO 循环变量 J 在 POST1 中失效”展示了图谱的用途：现象（“循环体只执行一次，求和与数组结果错误且没有任何报错”）、修正（“把循环变量改为 II、JJ、KK”）、如今拦截它的检查规则 `G021`，以及两个关联节点：“APDL 静态检查器”（由它规避）与“验证与坑点”（记载于）。

### 3.3 模板

![已验证模板](../docs/assets/atlas-templates.png)

每张卡片展示模型、分析类型、验证状态与主要实测结果。“在图中查看”跳到模板节点及其关联；“复制路径”复制 `.inp` 路径。

### 3.4 文献库

![文献库](../docs/assets/atlas-evidence.png)

共 6,678 条记录：4,849 篇论文与预印本、45 条 Ansys 官方文档、1,784 条书籍、规范与手册。可按记录类型、年份、语言与开放获取筛选。每条卡片提供落地页、开放获取 PDF 与 DOI 链接（存在时）。

文献库只是元数据：它告诉你到哪里查，并不代表每条记录都被逐篇阅读。

### 3.5 中文界面

![中文界面](../docs/assets/atlas-graph-zh.png)

右上角切换语言，选择会保存在本地并在下次启动时恢复。界面、分组名、节点标签、摘要、建模要点、现象与修正、模板与使用说明全部随语言切换。

## 4. 完整示例：35 m 五主梁桥

本流程只使用仓库内文件，所有数值都可在 `verification/` 中复核。

### 第 1 步 - 编写 BridgeSpec

`assets/schemas/bridge_spec.example.json` 描述一座 35 m 简支桥：5 片 T 梁、间距 2.5 m、桥宽 12 m、梁高 1.6 m、腹板 0.25 m、3 道横隔梁、C50 混凝土。关键字段：

```json
"typology": { "family": "grillage", "spans_m": [35.0], "total_length_m": 35.0, "deck_width_m": 12.0 },
"girders": { "count": 5, "spacing_m": 2.5, "edge_overhang_m": 1.0, "depth_m": 1.6,
             "web_thickness_m": 0.25, "bottom_flange_width_m": 0.6, "bottom_flange_thickness_m": 0.2,
             "top_flange_width_m": 2.5, "top_flange_thickness_m": 0.18 },
"supports": { "scheme": "simple", "bearing_type": "elastomeric", "bearings_per_support_line": 5,
              "restraints": ["UY", "UZ"], "longitudinal_fixed_count": 1 }
```

### 第 2 步 - 运行质量门

```bash
python scripts/model_qa.py assets/schemas/bridge_spec.example.json
```

```
[PASS] assets/schemas/bridge_spec.example.json: 0 errors, 0 warnings
  INFO    Q078 supports.longitudinal_fixed_count: 1 fixed bearing(s) over 2 support lines; all remaining bearings must be free in X (sliding).
  INFO    Q082 supports.bearing_type: Elastomeric bearings modelled as rigid restraints. If bearing deformation matters, switch to the spring scheme (template 07).
  derived:
    unit_set: SI (m, N, kg, Pa, m/s2)
    span_sum_m: 35.0
    edge_overhang_from_width_m: 1.0
    span_depth_ratio: 21.88
    section: {'area_m2': 0.875, 'centroid_from_bottom_m': 1.0726, 'Iyy_m4': 0.26009, 'Izz_m4': 0.23956, 'web_depth_m': 1.22}
    self_weight: {'per_girder_N_m': 21459.4, 'total_girders_N': 3755390.6, 'support_line_reaction_N': 1877695.3, ...}
```

继续之前，先把派生量与图纸核对：截面面积 0.875 m2、Iyy 0.260 m4 正是 APDL 中等效工字形截面将要复现的量。

### 第 3 步 - 生成 APDL

```bash
python scripts/generate_bridge_model.py assets/schemas/bridge_spec.example.json \
    -o verification/generated_grillage_example.inp \
    --report verification/generated_grillage_example.report.json
```

```
wrote verification\generated_grillage_example.inp (151 lines)
```

生成文件保持已验证的写法：第 1 行 `/BATCH`、三次插值 `BEAM188`、等效 `SECTYPE,BEAM,I`、横隔梁位于 `0`、`NSEG/2`、`NSEG` 三个站位、一个固定支座、`ACEL,0,GRAV,0`、显式反力求和与模态提取。注意跨中节点号用 `NINT(0.5*(NG-1))` 计算，因为 APDL 除法是浮点运算，`5/2` 等于 `2.5`。

### 第 4 步 - 静态检查并求解

```bash
python scripts/apdl_guard.py verification/generated_grillage_example.inp
python scripts/run_ansys_check.py verification/generated_grillage_example.inp \
    --json verification/generated_grillage_example.verification.json --timeout 240
```

```
[PASS] verification\generated_grillage_example.inp: 151 lines, 113 commands, 0 errors, 0 warnings
[VERIFIED          ] generated_grillage_example.inp: lint 0E/0W, solver errors=0 warnings=0 completed=True
```

解析结果：

| 参数 | 数值 | 含义 |
|---|---|---|
| `UY_MID` | -0.05333 m | 中梁跨中挠度 |
| `RY_LEFT` | 1,988,057.81 N | 左侧支座线反力 |
| `RY_RIGHT` | 1,988,057.81 N | 右侧支座线反力，对称 |
| `TVOL` | 162.125 m3 | 主梁 153.125 m3 + 横隔梁 9.0 m3 |
| `F1` / `F2` / `F3` | 2.045 / 2.373 / 2.685 Hz | 前三阶自振频率 |

手算平衡：`162.125 m3 * 2500 kg/m3 * 9.81 m/s2 = 3,976,116 N`，而 `2 * 1,988,057.81 = 3,976,115.6 N`，反力之和与自重一致（四舍五入范围内）。按单梁简支估算 `5*w*L^4/(384*E*I)`（仅主梁自重）得 49.5 mm；模型给出 53.3 mm，因为中梁承担的荷载大于均分份额，且计入了横隔梁重量与剪切变形。符号与量级都合理。

### 第 5 步 - 改为弹性支座

修改 spec 中两个字段后重新生成：

```json
"supports": { "scheme": "spring", "vertical_stiffness_N_m": 2.0e9 }
```

```
wrote verification\generated_grillage_spring.inp (187 lines)
assumptions made by the generator:
  - horizontal bearing stiffness not given: assumed 0.1*K_V = 2.000e+08 N/m.
  - transverse bearing stiffness not given: assumed 0.1*K_V = 2.000e+08 N/m.
[VERIFIED          ] generated_grillage_spring.inp: lint 0E/0W, solver errors=0 warnings=0 completed=True
```

| 参数 | 刚性支座 | 弹簧支座 |
|---|---|---|
| `UY_MID` | -0.05333 m | -0.05353 m |
| `UY_BEAR` | 0 | -0.0001876 m |
| `F1` / `F2` / `F3` | 2.045 / 2.373 / 2.685 Hz | 2.369 / 2.679 / 2.789 Hz |

跨中挠度增加 0.20 mm，基本就是支座沉降 0.188 mm；频率上升是因为弹簧提供了水平与横向约束。沉降也可手算核对：均分时 `3,976,116 N / (10 个支座 * 2.0e9 N/m) = 0.199 mm`，按实际分布为 0.188 mm。

这正是工具链的用法：改一个物理假定，重新生成，重新验证，再对比。

## 5. 与技能协作

### 5.1 四种模式

| 模式 | 典型请求 | 智能体做什么 |
|---|---|---|
| `new_model` | “按这张图纸建 3×30 m 连续箱梁” | BridgeSpec、质量门、理想化、改写模板、静态检查、求解、报告 |
| `review` | “提交前帮我检查这份 APDL” | 静态检查，把发现映射到坑点，核对理想化是否匹配问题 |
| `debug` | “UZ 小主元 / 零频模态 / 下挠 5 m” | 按现象匹配坑点目录，给出最小修正并重新验证 |
| `analysis` | “加一条移动荷载影响线” | 选择分析配方，检查前提（PSTRES、荷载步），提取结果 |

### 5.2 合格回答的样子

智能体的回答必须区分：

- **给定** - 来自图纸或文字并注明出处；
- **假定** - 不得不选取的数值，每条附理由与敏感性检查；
- **已建** - 理想化、单元、截面、支座、荷载；
- **已验证** - 实际运行了什么、哪个版本、有哪些警告、通过了哪些校核；
- **未验证** - 超出模型能力的物理机制。

如果回答声称“已验证”却没有给出求解日志或提取量，应视为未验证。

### 5.3 好用的提问方式

- “这是总体布置图和主梁截面（见附件）。建立梁格模型，列出所有假定值，并完成静力与 10 阶模态。”
- “业主要求支座沉降小于 0.5 mm。以这个 spec 为起点，对比刚性支座与 K_V = 2e9 N/m，给出差异。”
- “这个悬索桥模型下挠 4.9 m，先诊断原因，不要直接改参数。”
- “需要前 20 阶模态和横向模态参与质量，以模板 03 为基线。”

## 6. 脚本参考

### 6.1 `model_qa.py`

```
python scripts/model_qa.py SPEC.json [--pretty] [--json REPORT.json] [--quiet]
```

检查项：schema 标识；单位制自洽（SI、mm-N-t-MPa、m-kN-t-kPa）；分跨之和与总长；主梁片数与间距对桥宽闭合；外悬；梁高、腹板与翼缘合理性；跨高比；有效翼缘宽与间距；横隔梁高度；材料 E、nu、密度范围；支座方案、支座数量、竖向约束、纵向固定、弹簧刚度范围；自重开关与重力；分析请求；网格数（不少于 8、偶数、整数）；是否记录未决项。出现 error 时退出码为 1。

### 6.2 `apdl_guard.py`

```
python scripts/apdl_guard.py FILE.inp [FILE2.inp ...] [--templates] [--json REPORT.json] [--quiet]
```

| 规则 | 级别 | 检查内容 |
|---|---|---|
| G001 | error | `/BATCH` 是第一条命令且只出现一次 |
| G010-G012 | warning | 缺少 `/PREP7`、`SOLVE` 或 `FINISH` |
| G020-G023 | error | `*DO` 字段数、`*DO`/`*ENDDO` 与 `*IF`/`*ENDIF` 不配对、`*IF` 缺少 `THEN` |
| G021 | error / warning | 循环变量 `J`（任何位置均为 error），POST1 中的 `I`/`K`（warning） |
| G024 | error | 裸 `IF` |
| G025 | error | `*GET,...,NODE,0,...` |
| G026 | error | `*CFOPEN` 扩展名写进目录字段 |
| G027 | warning | 一次 `*STATUS` 输出多个参数 |
| G028 | error | 把 `INT()` 当函数使用 |
| G030 | error | `ANTYPE,BUCKLE` 之前没有静态 `PSTRES,ON` |
| G031 | warning | 模态分析中存在非零 `ACEL` |
| G032 | warning | `*DO` 循环内使用 `*VWRITE` |
| G033 | warning | 单元尚未创建就执行 `NUMMRG` |
| G034 | warning | `NLGEOM,ON` 静态步之后直接做 `PSTRES,ON` 模态 |
| G035 | warning | `COMBIN14` 未设置 `KEYOPT(2)` |
| G036 | error | `BEAM188/189` 使用实常数但没有 `SECTYPE` |
| G040 | warning | 命令不在已验证白名单中 |

静态检查通过只是必要条件，不能替代几何、单位与平衡校核。

### 6.3 `generate_bridge_model.py`

```
python scripts/generate_bridge_model.py SPEC.json -o MODEL.inp [--report REPORT.json] [--force]
```

适用范围：`grillage` 家族、单跨、SI 单位，`scheme` 为 `simple`、`spring` 或 `fixed`。生成器会把 `elements_per_span` 调整为偶数且能被（横隔梁站位数 − 1）整除，使横隔梁落在节点上，并在输出中报告该调整。弹簧支座未给出水平与横向刚度时按 `0.1*K_V` 假定，假定会写入 APDL 文件头注释与报告。`--force` 可在质量门报错时强行生成（不推荐，报告中仍保留错误）。

### 6.4 `run_ansys_check.py`

```
python scripts/run_ansys_check.py FILE.inp [--json OUT.json] [--mapdl PATH] [--timeout 240]
python scripts/run_ansys_check.py --templates --json verification/templates
```

状态值：`lint_failed`、`mapdl_not_found`、`run_failed`、`solver_errors`、`ran_with_warnings`、`verified`。只有 `verified` 表示运行完成且错误、警告均为零。JSON 记录包含输入文件 SHA-256、静态检查发现、求解器退出码、解析出的 `*STATUS` 参数与最多 5 条错误样例。

### 6.5 `tools/build_atlas_data.py`

```
python tools/build_atlas_data.py
```

合并 `tools/atlas_kg_core.py`、`atlas_kg_typologies.py`、`atlas_kg_analysis.py`、`atlas_kg_pitfalls.py`；为每个被引用的文档建立节点；删除悬空边；计算确定性的 3D 布局；按关键词得分为每个节点关联最多 6 条文献；写出 `atlas/data/knowledge_graph.json`、`knowledge_graph.js` 与 `sources.js`。

## 7. 扩展知识库

### 7.1 新增模板

1. 复制最接近的已验证模板，改写几何与支座。
2. 在文件头补充验证块（单位、坐标轴、理想化、适用范围）。
3. 运行 `python scripts/apdl_guard.py new.inp` 直到无错误。
4. 运行 `python scripts/run_ansys_check.py new.inp --json verification/templates/new.json` 直到状态为 `verified`。
5. 在 `tools/atlas_kg_pitfalls.py` 中增加 `tpl(...)` 条目，并连接到对应桥型与分析节点。
6. 运行 `python tools/build_atlas_data.py`；需要进入 EXE 时在 `atlas/` 下执行 `npm run package`。

### 7.2 新增图谱节点

在对应的 `tools/atlas_kg_*.py` 模块中追加 `add(N(...))`。字段包括：id、type、中英文标签、摘要与要点、引用文档、模板、标签，以及可选的 `extra`（现象、修正、检查规则、实测结果）。用 `L(source, target, type)` 增加关系边，然后运行 `python tools/build_atlas_data.py`。

### 7.3 重新打包可执行文件

```bash
cd atlas
npm install
npm run package
```

`electron/build.js` 会把 `node_modules/electron/dist` 中已安装的 Electron 运行时复制出来，将 `electron.exe` 改名为 `APDL-Bridge-Atlas.exe`，并把图谱源码放入 `resources/app`。安装好 Electron 后打包过程无需联网。

## 8. 故障排查

| 现象 | 可能原因 | 处理 |
|---|---|---|
| `ANSYSLI exited or could not read server port` | 许可证服务瞬时故障 | 重试一次；若反复出现，先检查许可证服务，再怀疑模型 |
| `/BATCH` 被忽略的警告 | `/BATCH` 不在第 1 行 | 移到第 1 行 |
| `ROTX` 小主元 | 单脊梁没有扭转约束 | 支座处约束 `ROTX`，或改用两主梁梁格 |
| 桁架 `UZ` 小主元 | 上平联未连接到受支承节点 | 增加端门架斜撑 |
| 挠度恰好为零 | 节点号错误（如浮点 `NG/2`） | 用 `NINT` 计算节点号，并在日志中核对 |
| 挠度大数倍 | 线性 `BEAM188` 或截面轴写反 | `KEYOPT(3)=3`、每跨 8–12 个单元、`SECDATA,depth,width` |
| 悬索桥下挠 4.9 m | 未开启 `NLGEOM` | `NLGEOM,ON`、`NSUBST,20,100,10`、`AUTOTS,ON` |
| 非线性静力后模态报错 | 直接在 `NLGEOM` 之后做 `PSTRES` 模态 | 插入一次 `NLGEOM,OFF` + `PSTRES,ON` 的线性静态分析 |
| `ANTYPE,BUCKLE` 提示缺少 `.esav` | 没有预应力步 | 先做静态 `PSTRES,ON` |
| `No dimensions set for parameter= INT` | `INT()` 不是 APDL 函数 | 改用 `NINT()` |
| `run_ansys_check` 报 `mapdl_not_found` | 本机路径不同 | 用 `--mapdl` 指定或设置 `MAPDL_EXE` |
| 虚拟机中图谱黑屏 | 无 GPU 加速 | 应用会自动退回软件 WebGL；更新显卡驱动或改用浏览器打开 |
| Electron 以普通 Node 方式启动 | 环境中设置了 `ELECTRON_RUN_AS_NODE=1` | 取消该变量后再执行 `npm start` |

## 9. 前后对比

| 未经检查的 LLM 生成 APDL 的常见问题 | 本程序包的做法 |
|---|---|
| 命令或 KEYOPT 取值在当前版本不存在 | 白名单静态检查 + 已验证命令卡片；未知命令在进入求解器之前被标记 |
| 几何看起来像图纸，但截面轴写反或间距不闭合 | 在生成 APDL 之前由 BridgeSpec 派生量（面积、Iyy、外悬、间距闭合）把关 |
| 模型能运行，却静默返回零挠度 | 模板与验证记录中显式计算节点号、累加反力并核对平衡 |
| 没有证据的“已验证”结论 | 与输入哈希绑定的验证记录；只有 0 错误 0 警告才记为 `verified` |
| 知识无法追溯 | 122 个节点的图谱连接桥型、单元、分析、坑点、模板与 6,678 条文献记录 |
| 同一个错误在下次会话中再次出现 | 20 个坑点被固化为检查规则、生成器防护或模板约定 |
