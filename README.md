# pic-insight

> **Integrated Photonics (PIC) Research Ideation, Structured Literature Insight Engine & Desensitized Prior-Art Checker**  
> An open-source Agent Skill and local SQLite + FTS5 knowledge base for integrated photonics research. Includes a public starter seed of **1,200 journal articles (2018–2026)**, **228 structured four-element insights (85 open-access section extracts + 143 abstracts)** across **6 balanced PIC subfields**, foundry physical baselines, and a venue-unrestricted prior-art verification workflow.

[![Release](https://img.shields.io/badge/release-v1.1-blue.svg)](#)
[![CI](https://github.com/2696326244zhang-ai/pic-insight/actions/workflows/ci.yml/badge.svg)](https://github.com/2696326244zhang-ai/pic-insight/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.9%2B%20(stdlib%20core)-brightgreen.svg)](#三快速上手)
[![Corpus](https://img.shields.io/badge/corpus-1%2C200%20papers%20%7C%20228%20insights%20%7C%2085%20OA%20fulltext-orange.svg)](#六大方向与-v10-公开种子库分布)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 一、项目定位与核心特性

在集成光子学（Photonic Integrated Circuits, PIC）文献调研与方案论证过程中，通用大模型辅助工作流常面临三类典型局限：**缺乏定量依据的定性综述、因检索范围受限（仅覆盖近期顶刊而忽略会议论文及专业期刊）导致的文献漏检与重复选题，以及忽视工艺容差与多物理场权衡的理想化设计假设**。

`pic-insight` 是一套面向集成光子学领域的 **Agent Skill 与本地 SQLite + FTS5 结构化文献检索工具**，主要特性如下：

- **六大方向均衡覆盖**：在 `source`、`modulator`、`passive`、`detector_sensor`、`nonlinear_quantum`、`compute_interconnect` 六大一级分类下各维护 200 篇主流期刊文献与 36–41 条结构化洞察，由数据库覆盖率统计动态识别薄弱方向，不预设单一器件偏好。
- **零外部依赖本地检索与领域同义词扩展（`v1.1`）**：核心建库、全文检索、分类筛选与先例查重仅依赖 Python 3.9+ 标准库；内置集成光子学高频同义词词典（如 `TFLN / LNOI / lithium niobate / LiNbO3`、`SiN / Si3N4 / silicon nitride`、`MRR / microring / micro-ring`、`MZM / Mach-Zehnder / MZI` 等），自动展开为语法安全的 FTS5 `OR` 查询，并支持通过 `--no-expand` 切换为精确字面匹配。
- **工艺与物理基线定量校验（`v1.1`）**：内置 [`data/foundry_baselines.md`](data/foundry_baselines.md)，汇总 SOI、SiN、TFLN、InP 四大主流平台的典型传播损耗、最小特征尺寸与侧壁倾角、热光/电光调谐指标（P<sub>π</sub>、V<sub>π</sub>L）、耦合损耗及热管理与异质集成瓶颈。模式 C 评估前需逐项对标平台基线，对超出基线 1 个数量级以上且缺乏明确物理依据的假设触发高风险警示并写入否决阈值（Kill-Switch）。
- **开箱即用**：仓库附带 612 KB 公开种子文件 [`data/starter_seed.json.gz`](data/starter_seed.json.gz)，执行单条初始化命令即可在本地重建完整数据库与 FTS5 索引。
- **三种工作模式**：
  - **模式 A（领域概览）**：统计各分类覆盖度，汇总指定方向的高频技术瓶颈与代表性性能指标（FoM）。
  - **模式 B（方案生成）**：基于本地 `problems` 与 `insights` 记录，结合 `G01–G06` 集成光子学设计视角提出候选方案，经可行性审查与脱敏先例查重后输出结构化评估卡片并记录至 `outputs/ideas_backlog.md`。
  - **模式 C（方案定量评估）**：对已有技术构想进行物理基线比对、全时段脱敏先例查重、主要审稿风险分析、定量否决阈值（Kill-Switch）设定及改进方向建议。

### 六大方向与 v1.0 公开种子库分布

种子库文献来源于 10 本集成光子学主流期刊（*Nature Photonics*、*Optica*、*Light: Science & Applications*、*Laser & Photonics Reviews*、*ACS Photonics*、*Photonics Research*、*Optics Express*、*Optics Letters*、*Journal of Lightwave Technology*、*Nanophotonics*，发表年份 2018–2026）：

| 一级分类 (`category`) | 覆盖范围 | 文献底池 | OA 占比 | 平均被引 | 已读 OA 章节 | 瓶颈 (`problems`) | 结构化洞察 (`insights`) | 待抽取 (`pending`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`source`** | 片上光源（III-V 混合、稀土掺杂、微腔/外腔/DFB/DBR 激光器） | 200 | 68% | 30.0 | 14 | 37 | 37 | 150 |
| **`modulator`** | 光调制器（MZM、MRM、EAM、慢光/行波/声光/混合调制器） | 200 | 58% | 32.1 | 12 | 38 | 38 | 150 |
| **`passive`** | 无源波导与光路调控（光栅/端面耦合、AWG、SWG、弯曲/交叉、光开关） | 200 | 56% | 32.2 | 12 | 41 | 41 | 150 |
| **`detector_sensor`** | 光电探测与片上传感（高速 Ge/2D/CQD 探测器、片上光谱仪、OPA/LiDAR） | 200 | 55% | 32.6 | 8 | 37 | 37 | 150 |
| **`nonlinear_quantum`** | 非线性与量子光子学（Kerr/EO 孤子光频梳、SHG/OPO、量子光子芯片） | 200 | 66% | 45.4 | 24 | 39 | 39 | 150 |
| **`compute_interconnect`** | 光计算、光互连与封装（ONN/SNN/储层计算、CPO、光电协同封装） | 200 | 70% | 36.6 | 15 | 36 | 36 | 150 |
| **合计** | **六大方向均衡分布** | **1,200** | **62.3%** | **34.8** | **85** | **228** | **228** | **900** |

---

## 二、质量控制与文献查重机制

为提升文献抽取的证据可追溯性与方案评估的严谨性，`pic-insight` 在数据入库、正文读取、先例查重与方案评审四个环节设置了明确约束：

1. **四要素结构化入库校验**  
   `scripts/import_insights.py` 在写入数据库前强制校验每条洞察包含四个非空字段：
   - `conflict`：常规方案面临的核心物理矛盾或工程折中；
   - `mechanism`：所采用的具体器件结构、物理效应或解析关系；
   - `quant_gain`：相较基准方案（Baseline）的定量性能提升（无明确数值时标注 `qualitative`；综述文献仅在给出明确性能上限或折中边界时入库并标注 `(Review)`）；
   - `boundary`：适用材料平台、工作波段及工艺/性能失效边界。
2. **合法 OA 章节提取与摘要自动降级**  
   `scripts/fetch_oa_sections.py` 仅对 `is_oa = 1` 且具有合法开放获取链接或 arXiv 源的论文按需下载正文，剥离参考文献后提取 3 个核心片段（引言问题段、设计与工艺参数段、讨论与局限性段）并标注 `[SOURCE: OA_FULLTEXT]`；对非开放获取文献或访问受限链接不绕过访问控制，而是自动回退至数据库摘要并标注 `[FALLBACK: ABSTRACT_ONLY]`，入库时严格记录 `read_depth = "abstract"` 及 `Abstract-only limit`，避免无依据的参数推断。
3. **跨期刊全时段脱敏先例查重**  
   本地库聚焦 10 本主流期刊以保持信息密度，而查重脚本 `scripts/pic_web_search.py` **不设期刊白名单**，面向 OpenAlex 全量期刊与会议论文集（覆盖 *Optics Communications*、*Applied Optics*、*IEEE PTL/PJ*、*MDPI*、*CLEO/OFC/ECOC* 等）及 arXiv `physics.optics` 检索：
   - 支持 `--years 0` 全时段检索（默认 `--years 10`，可选 `--years 2` 检索近期进展）；
   - 模式 B 终审与模式 C 评估要求执行不少于 2 组不同同义词或机理组合的 `--years 0` 检索；
   - 严禁给出“绝对首创 / 未见发表”等绝对化结论，须如实报告检索范围、检索词、最接近已有工作及关键差异，并附 1–2 条可用于 Google Scholar 人工复核的检索式；
   - 隐私约束：外部检索仅提交脱敏后的通用英文技术术语，不包含未公开的完整构想或特定参数组合。
4. **基线比对、否决阈值与防通胀评分**  
   所有保留方案均须参照 [`data/foundry_baselines.md`](data/foundry_baselines.md) 设定定量否决阈值（Kill-Switch），明确首轮仿真未达标的止损条件；五维评分严格遵循校准标尺：`2.5–3.0`（常规可发表水平）、`3.5–4.0`（主流期刊竞争水平）、`4.5–5.0`（突破长期物理限制的少数方案）。

---

## 三、快速上手

### 1. 克隆仓库并初始化本地数据库

核心流程仅需 **Python 3.9+ 标准库**：

```bash
git clone https://github.com/2696326244zhang-ai/pic-insight.git
cd pic-insight

# 一键建表、导入 1,200 篇公开文献底池与 228 条洞察，并重建 FTS5 索引
python scripts/init_db.py --seed data/starter_seed.json.gz
```

> 如需使用 `fetch_oa_sections.py` 解析合法 OA PDF 或使用可选工具 `ingest_local.py` 读取本地 PDF，请安装可选依赖：`pip install -r requirements.txt`（仅 `pymupdf`）。

### 2. 本地检索与覆盖率查询

```bash
# 查看六大方向覆盖率、OA 占比与待抽取数量
python scripts/pic_kb_client.py --stats

# 按关键词与分类检索洞察（默认开启 PIC 领域同义词自动扩展）
python scripts/pic_kb_client.py -t insights -c modulator -q "LNOI" -n 5

# 关闭同义词扩展，执行精确字面匹配
python scripts/pic_kb_client.py -t insights -q "LNOI" --no-expand -n 5

# 导出待抽取文献（balanced 模式：高被引经典与 2024–2026 近期文献均衡混排）
python scripts/pic_kb_client.py --unextracted -c source --sort balanced -n 10
```

### 3. 增量扩容与全时段脱敏查重

```bash
# 按分类补充最新主流期刊元数据与合法 OA 链接
python scripts/fetch_openalex.py --category passive --year-from 2024 --limit 20

# 按需提取少量合法 OA 章节片段（非 OA 或受限链接自动降级为摘要）
python scripts/fetch_oa_sections.py --category modulator --limit 5 --sort balanced

# 不限期刊与年份的全时段先例查重（仅输入脱敏英文通用术语）
python scripts/pic_web_search.py "silicon nitride loaded lithium niobate slow light modulator" --years 0 --limit 8
```

### 4. 在 IDE Agent 中调用

将本仓库的 [`SKILL.md`](SKILL.md) 接入编程或科研 Agent（如 Antigravity、Cursor、Claude Code、Codex）后，可直接按模式调用：

- **模式 A（领域概览）**：`使用 pic-insight 的模式 A，统计当前 modulator 与 passive 分类的高频物理瓶颈与代表性指标。`
- **模式 B（方案生成）**：`使用 pic-insight 的模式 B，围绕“片上高集成度、低功耗光频梳或电光调制器”生成候选方案，标注引用的本地 insight_id 并执行多组 --years 0 先例查重。`
- **模式 C（方案定量评估）**：`使用 pic-insight 的模式 C，参照 data/foundry_baselines.md 对以下构想进行可行性评估：[简述通用物理机制与平台]，输出主要审稿风险、定量 Kill-Switch 与改进方向。`

---

## 四、应用示例（模式 B 方案生成 → 模式 C 定量可行性评估）

以下公开测试案例展示了 `pic-insight` 如何基于本地文献洞察提出交叉设计方案，并通过模式 C 的物理基线校验与审稿视角分析识别潜在失效风险、修正乐观评分并建立首轮仿真止损条件。

### 阶段 1：模式 B（方案生成与初筛淘汰）

- **测试问题**：在薄膜铌酸锂（TFLN）或硅基混合集成平台上，如何缓解片上电光调制器在低 V<sub>π</sub>L / 高带宽与紧凑尺寸、低插入损耗、工艺容差之间的经典折中？
- **初筛淘汰方案**：*非厄米近金属低损通道 + 1 mm 驻波电极紧耦合 TFLN 调制器*。因违背物理自洽性与工艺可行性约束被直接排除：局域传输损耗约 `10⁻² dB/μm`（即 `10 dB/mm`），即使缩短至 `0.5–1.0 mm` 仍对应 `5–10 dB` 金属吸收损耗；同时亚百纳米电极间隙将显著增大高频趋肤电阻，削弱高 Q 驻波电极的射频场增强效应。
- **初始候选方案（Idea 1）**：*免刻蚀 LN 的 SiN 负载弱慢光 + 厚 BOX 免掏空容性加载行波（CL-TWE）TFLN 调制器*（组合视角 `G01 + G03 + G04 + G05`）。其核心设想是在未刻蚀的 X-cut TFLN 平板上通过 DUV 单步刻蚀弱色散 SiN 周期微扰波导，将光群折射率 n<sub>g</sub> 温和抬升至 `3.6–4.0`，从而与厚 BOX 未掏空硅衬底上 CL-TWE 电极较高的微波折射率 n<sub>RF</sub> 实现速度匹配，同时规避 LN 深刻蚀与硅衬底掏空工艺。
  - 在未引入基线校验与防通胀标尺前，该方案初始综合评分为 **`4.5 / 5.0`**。

### 阶段 2：模式 C（定量可行性评估与评分校准）

依据 [`data/foundry_baselines.md`](data/foundry_baselines.md) 与审稿评估协议对该方案进行逐项核查后，识别出 3 项关键物理与工艺风险：

1. **电光净效率乘积折损（Γ<sub>LN</sub> · S 净收益风险）**：在 1550 nm 波段，SiN 折射率（n ≈ 2.00）低于 X-cut TFLN（n<sub>e</sub> ≈ 2.14）。在不刻蚀 LN 的前提下仅靠上层 SiN 周期结构打开慢光带边，往往需要将 45%–55% 的光场能量引入无电光效应的 SiN 负载层，导致铌酸锂光场限制因子 Γ<sub>LN</sub> 由常规刻蚀脊波导的 ~75% 降至 35%–45%。若 Γ<sub>LN</sub> 折损至原值的 0.55 倍而慢光因子仅提升 1.6 倍，则净调制效率因子 0.55 × 1.6 = 0.88 < 1.0，实际 V<sub>π</sub>L 反而劣于常规厚 BOX 直波导 TFLN 调制器（约 `1.25 V·cm`）；同时，未刻蚀连续 LN 平板在强周期调制下还可能引入横向平板漏模损耗。
2. **慢光散射放大（∝ n<sub>g</sub>²）与带边工艺漂移**：一维周期光栅带边模式在刻蚀的 SiN 齿侧壁处具有较高场强，背向散射损耗随 (n<sub>g</sub> / n<sub>0</sub>)² 放大；此外，常规 1D 带边平坦窗口较窄，DUV 工艺中常见的 `±10 nm` 线宽偏差可引起 `5–8 nm` 带边频移，导致工作波长落入阻带或偏离慢光速度匹配区。
3. **厚 BOX 高 n<sub>RF</sub> 慢波电极的阻抗失配与衬底损耗**：在未掏空硅衬底上通过增大分布电容 C<sub>RF</sub> 将 n<sub>RF</sub> 抬升至 `3.8–4.0`，会使特征阻抗 Z<sub>0</sub> = (L<sub>RF</sub> / C<sub>RF</sub>)<sup>1/2</sup> 下降至 `30–38 Ω`，偏离 `50 Ω` 匹配条件并恶化回波损耗 S<sub>11</sub>；若未采用高阻硅衬底（HR-Si ≥ 3–5 kΩ·cm），穿透 BOX 层的微波场将在 40–67 GHz 引入显著衬底介电损耗。

**首轮仿真定量否决阈值（Kill-Switch）**：

| 评估维度 | 首轮仿真校验指标 | 定量否决阈值（触及即终止或重构方案） |
| :--- | :--- | :--- |
| **Kill-Switch #1（电光净效率）** | 3D FDTD / MODE 仿真 M<sub>EO</sub> 与推挽 V<sub>π</sub>L | Γ<sub>LN</sub> · (n<sub>g</sub> / 2.2) < 1.15 或推挽 V<sub>π</sub>L > 1.0 V·cm |
| **Kill-Switch #2（带宽与传输损耗）** | n<sub>g</sub> 波动 ≤ ±10% 的平坦窗口 Δλ<sub>flat</sub> 与慢光段损耗 | Δλ<sub>flat</sub> < 15 nm 或计入侧壁粗糙度后慢光段损耗 > 3.0 dB/cm |
| **Kill-Switch #3（射频阻抗与衰减）** | HFSS / FEEM 仿真未掏空 HR-Si + 厚 BOX 上 CL-TWE | 在 n<sub>RF</sub> ∈ [3.6, 4.0]、Z<sub>0</sub> ∈ [45, 55] Ω 条件下，α<sub>RF</sub>(50 GHz) > 0.8 dB/mm 或 S<sub>11</sub> > −12 dB |

**校准评分与可行改进方向**：
- 经防通胀标尺重估后，该方案综合评分由 **`4.5 / 5.0`** 调整为 **`3.7 / 5.0`**（创新性 `3.8` / 仿真可行性 `4.2` / 指标竞争力 `3.5` / 工艺容差 `3.2` / 投入产出比 `3.8`）。
- 对应提出 3 项具体改进方向：
  1. **抑制 Γ<sub>LN</sub> 稀释**：采用极薄高折射率负载层（如 60–90 nm a-Si / TiO<sub>2</sub>）、极浅刻蚀 LN（~50 nm）或侧置双条 SiN 加载结构，将主模能量集中于 X-cut TFLN 内部（目标 Γ<sub>LN</sub> > 60%），配合适度慢光因子（n<sub>g</sub> ≈ 3.0–3.4）；
  2. **展宽平坦慢光窗口**：以啁啾/变迹（apodized）光栅或耦合双周期色散工程化结构替代均匀 1D 光栅，在适度牺牲峰值 n<sub>g</sub> 的前提下获取 `>30 nm` 平坦窗口以吸收 `±15 nm` DUV 线宽偏差；
  3. **协同维持 50 Ω 阻抗**：在厚 BOX（≥ 3 μm）与高阻硅（HR-Si ≥ 5 kΩ·cm）衬底上，采用分节感性高阻桥结合周期性细指电容加载，同步提升 L<sub>RF</sub> 与 C<sub>RF</sub>，在维持 n<sub>RF</sub> ≈ 3.2–3.5 的同时将 Z<sub>0</sub> 稳定在 `48–52 Ω`。

---

## 五、仓库目录结构

```text
pic-insight/
├── SKILL.md                    # Agent Skill 协议定义（六大分类、四要素标准、G01-G06、评审约束与三模式路由）
├── README.md                   # 项目说明、架构文档与示例
├── LICENSE                     # MIT License
├── requirements.txt            # 可选 PDF 解析依赖说明（核心检索与建库零第三方依赖）
├── .gitignore                  # 忽略本地 SQLite 运行库、临时切片、PDF 与私有输出
├── .github/
│   └── workflows/
│       └── ci.yml              # GitHub Actions 自动化检查（语法、洁净建库、统计与同义词检索测试）
├── data/
│   ├── foundry_baselines.md    # SOI / SiN / TFLN / InP 四大平台工艺与物理基线参考表（Mode C 约束）
│   └── starter_seed.json.gz    # v1.0 公开种子库（1,200 篇文献元数据+摘要、228 瓶颈、228 结构化洞察）
├── db/
│   └── schema.sql              # SQLite + FTS5 数据库表结构与索引触发器
└── scripts/
    ├── init_db.py              # 初始化数据库、导入 .json/.json.gz 种子文件并重建 FTS5 索引
    ├── pic_kb_client.py        # 本地 FTS5 检索（含 PIC 同义词自动扩展）、覆盖率统计与均衡选样
    ├── fetch_openalex.py       # 通过 OpenAlex / arXiv 按六大分类抓取主流期刊元数据与合法 OA 链接
    ├── fetch_oa_sections.py    # 合法 OA 关键章节提取与非 OA/受限链接自动摘要降级脚本
    ├── import_insights.py      # 四要素校验与去重批量入库脚本（支持 .json / .json.gz）
    ├── pic_web_search.py       # 不限期刊白名单、支持 --years 0 全时段的脱敏先例查重脚本
    └── ingest_local.py         # 可选扩展工具：仅在显式指定 --source 时提取 PDF 前 2 页与结论页
```

---

## 六、版权与合规声明

- 本仓库及公开种子文件 [`data/starter_seed.json.gz`](data/starter_seed.json.gz) **仅包含公开文献元数据（DOI、标题、年份、期刊、被引数、合法 OA 链接）、公开摘要及浓缩后的结构化四要素洞察**，**不存储或分发任何受版权保护的论文 PDF 或完整原文**。
- `scripts/fetch_oa_sections.py` 严格遵守开放获取合规边界，不绕过任何出版商访问控制或付费墙；非开放获取文献或受限链接一律自动回退至摘要模式并如实标记 `read_depth = "abstract"`。
- 本项目由 **hudks**（[2696326244zhang-ai/pic-insight](https://github.com/2696326244zhang-ai/pic-insight)）开源维护，采用 [MIT License](LICENSE) 发布。
