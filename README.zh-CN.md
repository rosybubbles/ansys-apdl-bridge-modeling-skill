# ANSYS APDL 桥梁建模技能

一个用于构建、审查和调试 ANSYS Mechanical APDL 桥梁模型的智能体技能（Agent Skill）与离线知识图谱。整个项目围绕一条原则：**模型的可靠性取决于其背后的证据**。仓库中的每一种命令写法，要么在 ANSYS 18.0 中实际运行过，要么明确标注为文档级知识。

<p>
  <img alt="license" src="https://img.shields.io/badge/license-MIT-blue">
  <img alt="ANSYS" src="https://img.shields.io/badge/ANSYS%20MAPDL-18.0%20verified-0f766e">
  <img alt="templates" src="https://img.shields.io/badge/verified%20templates-9-db2777">
  <img alt="pitfalls" src="https://img.shields.io/badge/documented%20pitfalls-20-dc2626">
  <img alt="records" src="https://img.shields.io/badge/bibliographic%20records-6%2C678-475569">
  <img alt="atlas" src="https://img.shields.io/badge/atlas%20nodes-122%20%2F%20links-309-2563eb">
</p>

![APDL Bridge Atlas 知识图谱](docs/assets/atlas-graph-zh.png)

## 仓库内容

| 组成部分 | 位置 | 作用 |
|---|---|---|
| 智能体技能 | `SKILL.md` | 入口：任务路由、工作流、理想化选择、命令约定与报告规则 |
| 参考文档 | `references/01`–`09` | 图纸读取、APDL 基础、单元与截面、桥型配方、荷载与分析、连接与支座、验证与坑点、命令卡片、证据说明 |
| 已验证模板 | `assets/templates/` | 9 个在 ANSYS 18.0 中 0 错误 0 警告运行的完整 APDL 模型 |
| 验证记录 | `verification/` | 每个模板的输入 SHA-256、静态检查结果、`*STATUS` 参数与求解日志 |
| 确定性工具 | `scripts/` | BridgeSpec 质量门、APDL 静态检查器、参数化生成器、求解包装器 |
| 文献库 | `sources/` | 6,678 条记录，提供 JSONL、CSV、BibTeX、RIS 与图谱精简索引 |
| 3D 知识图谱 | `atlas/` | 离线桌面应用（Electron）：中英文图谱、模板库、文献库、使用说明 |
| Windows 可执行文件 | `dist/APDL-Bridge-Atlas-win32-x64/` | 双击 `APDL-Bridge-Atlas.exe` 即可运行 |
| 文档 | `docs/` | 中英文图文使用说明与截图 |

## 实测结果

以下数值均解析自 `verification/logs/` 中的求解输出；每个模板在 `verification/templates/` 中有与输入哈希绑定的记录。

| # | 模板 | 分析 | 主要结果 | 状态 |
|---|---|---|---|---|
| 01 | 简支 T 梁桥格栅 | 静力、模态 | 跨中 UY -27.209 mm；体积 108.1875 m3；总反力 2,653,298 N = 自重；前三阶 2.759 / 3.251 / 3.570 Hz | 0 错误 0 警告 |
| 02 | 三跨连续箱梁（SHELL181） | 静力、模态 | 跨中 UY -3.395 mm；体积 720.48 m3；总反力 17,669,772 N；前三阶 5.757 / 8.017 / 9.535 Hz | 0 错误 0 警告 |
| 03 | 单塔斜拉桥 | 静力、模态 | 距塔 50 m 桥面 UY -53.56 mm；塔顶 UX -0.94 mm；8 根索均受拉 316.8–800.2 kN；20 阶模态 0.107–1.634 Hz | 0 错误 0 警告 |
| 04 | 双肋拱桥 | 静力、模态 | 拱顶 UY -2.233 mm；四分点 -9.544 mm；体积 583.205 m3；总反力 14,303,108 N；前三阶 0.394 / 0.846 / 1.462 Hz | 0 错误 0 警告 |
| 05 | 三跨悬索桥 | 几何非线性静力、预应力模态 | 跨中 UY -0.731 m（线弹性解为 4.97 m）；塔顶 UX 0.0917 m；总反力 228,023,873 N；前三阶 0.173 / 0.228 / 0.231 Hz | 0 错误 0 警告 |
| 06 | 80 m 下承式钢桁架 | 静力、模态 | 跨中 UY -82.60 mm；体积 12.0619 m3；总反力 1,928,873 N = 自重 + 1 MN；前三阶 1.949 / 3.168 / 4.164 Hz | 0 错误 0 警告 |
| 07 | 四支座板式橡胶支座弹簧 | 静力、模态 | 跨中 UY -50.41 mm；支座沉降 -0.2340 mm = W/(4*K_V)；总反力 1,872,174 N；前三阶 2.563 / 3.216 / 3.681 Hz | 0 错误 0 警告 |
| 08 | 30 m 桥墩特征值屈曲 | 屈曲 | 第一屈曲因子 16.3288（Euler 估算 16.34）；方形截面对称，第二因子相同 | 0 错误 0 警告 |
| 09 | 移动荷载影响线 | 21 个静力步 | 峰值挠度 -0.04673 m，Euler-Bernoulli 解 -0.04650 m（差 0.49%）；CSV 共 22 行 | 0 错误 0 警告 |

另有两个由 `assets/schemas/bridge_spec.example.json` 生成的模型同样在 ANSYS 18.0 中验证通过：刚性支座梁格（`verification/generated_grillage_example.verification.json`）与弹簧支座变体（`verification/generated_grillage_spring.verification.json`），均为 0 错误 0 警告。

## 快速开始

### 1. 在智能体中使用技能

把仓库复制到智能体的技能目录，例如 `~/.workbuddy/skills/ansys-apdl-bridge-modeling/` 或项目内的 `.workbuddy/skills/`。`SKILL.md` 的 YAML 头会完成自描述。

典型请求：

- “按附件图纸建 3×30 m 连续箱梁并做模态分析。”
- “提交集群之前帮我审查这份 APDL 文件。”
- “悬索桥模型下挠 5 m，模态也报错，问题在哪？”
- “给 20 m 简支梁做移动荷载影响线。”

智能体会先写 BridgeSpec、跑质量门、选理想化、改写已验证模板、静态检查，然后才声称求解结果，并在最终回答中区分 **给定 / 假定 / 已建 / 已验证 / 未验证**。

### 2. 运行确定性检查

```bash
# 1) 检查桥梁参数表
python scripts/model_qa.py assets/schemas/bridge_spec.example.json --pretty

# 2) 静态检查任意 APDL（或全部模板）
python scripts/apdl_guard.py my_model.inp
python scripts/apdl_guard.py --templates

# 3) 由 spec 生成梁格模型（SI 单位、单跨）
python scripts/generate_bridge_model.py assets/schemas/bridge_spec.example.json -o out/model.inp --report out/model_report.json

# 4) 静态检查 + 调用 ANSYS + 写出验证记录
python scripts/run_ansys_check.py out/model.inp --json out/model.verification.json --timeout 240
```

`run_ansys_check.py` 默认查找以下路径的 MAPDL，可用 `--mapdl` 或环境变量 `MAPDL_EXE` 覆盖：

```
D:\software\installed_files\ANSYS 18.0\ANSYS Inc\v180\ANSYS\bin\winx64\MAPDL.exe
```

脚本只需要 Python 3.9+ 与标准库；`tools/collect_sources.py` 额外需要 `requests`。

### 3. 打开知识图谱

- **Windows 可执行文件**：运行 `dist/APDL-Bridge-Atlas-win32-x64/APDL-Bridge-Atlas.exe`，无需安装、无需联网、无控制台窗口。
- **源码运行**：`cd atlas && npm install && npm start`
- **浏览器打开**：直接打开 `atlas/index.html`，`file://` 下可用。

支持深链接：`index.html?lang=zh#templates`、`index.html?node=pit:loop_index#graph`。

## 工作流

```
图纸 / 文字
      │
      ▼
BridgeSpec（JSON） ──► model_qa.py ──► error 阻止生成，warning 必须复核
      │
      ▼
理想化选择 + 模板选择（references 01、03、04）
      │
      ▼
APDL 模型 ──► apdl_guard.py ──► run_ansys_check.py ──► 与哈希绑定的验证记录
      │
      ▼
报告：给定 / 假定 / 已建 / 已验证 / 未验证
```

`scripts/generate_bridge_model.py` 生成符合已验证模板写法的单跨梁格：等效工字形截面 + 三次 `BEAM188`、落在节点上的横隔梁、`simple` / `spring` / `fixed` 三种支座方案、可选附加恒载与集中荷载、静力与模态提取，以及包含给定、假定与未决项的 JSON 报告。质量门报错、非 `grillage` 家族、多跨或非 SI 单位时拒绝生成。

## 知识库与二十个已验证坑点

`references/` 下九份文档覆盖 15 类桥型、15 类分析、15 种单元、截面与材料规则、支座与边界模式。以下 20 个失效模式均在开发过程中真实出现、修复，并被固化进检查规则、生成器或验证流程：

`/BATCH` 不在第一行 · `*DO` 循环变量 `J` 导致 POST1 循环只执行一次 · `*GET,...,NODE,0` · `*CFOPEN` 扩展名写错字段 · 数组循环内的 `*VWRITE` · `ACEL` 符号 · 单个线性 `BEAM188` 单元挠度偏大 1.87 倍 · `SECTYPE,BEAM,RECT` 的 B/H 写反 · 单脊梁缺少 `ROTX` 约束 · 桁架上平联形成 `UZ` 机构 · 悬索桥未开 `NLGEOM` · `NLGEOM` 静力后直接做 `PSTRES` 模态 · 屈曲缺少预应力步 · `COMBIN14` 未设 `KEYOPT(2)` · 单元创建前执行 `NUMMRG` · `INT()` 函数不存在 · 索引运算中的浮点除法（五主梁时 `NG/2 = 2.5`）· 在未约束节点提取反力 · 裸 `IF` 被当作参数 · 杜撰或版本不符的命令。

## 3D 知识图谱

| | |
|---|---|
| ![已验证模板](docs/assets/atlas-templates.png) | ![文献库](docs/assets/atlas-evidence.png) |
| 带实测结果的已验证模板库 | 6,678 条可检索文献的文献库 |

功能：

- **3D 知识图谱**：122 个节点、309 条带类型的关系、10 个分组，three.js 渲染与轨道相机；分组筛选、搜索、邻接高亮、标签密度、聚焦动画、自动旋转。
- **全链路中英文切换**：界面、分组、节点标签、摘要、建模要点、现象与修正全部双语。
- **节点详情**：摘要、建模要点、坑点现象与修正、检查规则、模板实测结果、按关系类型分组的关联、来源文档与匹配文献。
- **文献库**：标题、摘要、作者、来源、DOI 全文检索；按类型、年份、语言、开放获取筛选；每页 25 条。
- **模板页**：9 个已验证模型的卡片与对照表。
- **离线**：数据以 JavaScript 载荷随包提供；桌面版只在你点击外部文献链接时调用系统浏览器。

重建图谱数据与重新打包：

```bash
python tools/build_atlas_data.py     # 生成 knowledge_graph.json/.js 与 sources.js，确定性 3D 布局
cd atlas && npm install && npm run package   # 输出到 ../dist/APDL-Bridge-Atlas-win32-x64/
```

## 证据与边界

文献库由 `tools/collect_sources.py` 采集：50 个 OpenAlex 定向查询（每查询 200 条，相关性过滤与 DOI/OpenAlex ID 去重后保留 6,609 条）、45 条 Ansys 官方文档、24 条精选书籍/规范/手册，共 6,678 条，其中 4,674 条有 DOI，2,708 条开放获取。

| 等级 | 含义 |
|---|---|
| E1 | 在 ANSYS 18.0 中实际运行并从输出文件解析 |
| E2 | Ansys 官方文档 |
| E3 | 教材、规范与手册 |
| E4 | 同行评议或预印本元数据 |
| E5 | 开放获取全文链接 |

**边界**：6,678 条记录是元数据，能证明覆盖面与可追溯性，不代表每篇论文都被逐篇精读；OpenAlex 对中文期刊的覆盖并不完整；验证绑定 ANSYS 18.0，新版本部分命令写法不同（例如 `LINK180` 面积改用 `SECTYPE,LINK`）；特征值屈曲是上限；梁格或单脊梁模型不能作为局部应力、疲劳或锚固区校核的依据。

## 环境要求

- Python 3.9+（仅重新采集文献时需要 `requests`）
- ANSYS Mechanical APDL 18.0 及以上（模板在 18.0 上验证）
- Node.js 18+（仅在重建图谱或重新打包桌面应用时需要）

## 文档

- [中文使用说明](docs/USER_GUIDE_zh-CN.md)
- [English user guide](docs/USER_GUIDE_EN.md)
- [English README](README.md)

## 许可

MIT，见 [LICENSE](LICENSE)。Ansys 与 ANSYS Mechanical APDL 是 Ansys, Inc. 的商标；本项目与 Ansys 无隶属或背书关系。
