# pic-insight

[English](README.md) | 简体中文

> **集成光子学（PIC）科研方案论证、机制与冲突图谱、结构化文献洞察引擎与脱敏先例查重工具**  
> 一套面向集成光子学研究者的开源 Agent Skill 与本地 SQLite + FTS5 知识库系统。内置 **1,371 篇同行评审期刊文献（1994–2026）**、覆盖 **六大均衡子方向** 的 **228 条四要素结构化洞察（含 85 篇合法 OA 章节提取与 143 篇摘要）**，归并沉淀为 **30 张保留条件分歧的跨论文机制与冲突图谱（`data/atlas/`）**，配合工艺与物理基线、确定性光子学核算工具及跨期刊全时段先例查重管线。

[![Release](https://img.shields.io/badge/release-v1.4.1-blue.svg)](CHANGELOG.md)
[![CI](https://github.com/2696326244zhang-ai/pic-insight/actions/workflows/ci.yml/badge.svg)](https://github.com/2696326244zhang-ai/pic-insight/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.9%2B%20(stdlib%20core)-brightgreen.svg)](#快速上手)
[![Corpus](https://img.shields.io/badge/corpus-1%2C371%20papers%20%7C%20228%20insights%20%7C%2030%20atlas%20cards-orange.svg)](#六大方向与公开种子库分布)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 一、项目概述与系统架构

在集成光子学（Photonic Integrated Circuits, PIC）文献调研与方案论证过程中，通用大模型辅助工作流常面临三类局限：缺乏定量依据的定性综述、因检索范围受限（忽略会议论文与专业期刊）导致的文献漏检与重复选题，以及忽视工艺容差与多物理场耦合约束的理想化设计假设。

`pic-insight` 将本地零 Token 消耗的 SQLite + FTS5 结构化文献检索库与集成光子学工艺物理基线、标准化 Agent 评审协议结合，构建可复现的科研调研闭环：

```mermaid
flowchart TD
    subgraph KB["1. 公开知识底座（本地 0-Token 检索）"]
        A1["data/starter_seed.json.gz (1,371 篇文献 / 228 条洞察)"]
        A2["scripts/fetch_openalex.py & fetch_oa_sections.py"]
        A1 --> DB[("db/pic_insight.db (SQLite + FTS5)")]
        A2 --> DB
        DB --> KBC["scripts/pic_kb_client.py (FTS5 + 同义词扩展 + --export-category)"]
        DB -->|"批量增量归并"| ATLAS["data/atlas/ (30 张机制与冲突图谱，显式保留条件分歧)"]
    end

    subgraph TWOSTAGE["2. 宏观优先 + 两阶段解耦工作流 (SKILL.md)"]
        S1["Stage 1: 跨领域机制发散 (--atlas index + 迁移接口 + G01-G06)"]
        S2["Stage 2: 硬物理严审与剪枝 (冲突矩阵 + pic_calc + 基线审计 + Kill-Switch)"]
        S1 --> S2
    end

    ATLAS -->|"宏观图谱优先"| S1
    ATLAS -->|"条件外推核查"| S2
    KBC -->|"单篇细粒度先例补充"| S1
    KBC -->|"模式 A 调研与增量导出"| ATLAS
    CALC["scripts/pic_calc.py (布拉格 / 电光 / 增益 / 谐振腔确定性核算)"] --> S2
    FB["data/foundry_baselines.md (SOI / SiN / TFLN / InP 与有源增益基线)"] --> S2
    WS["scripts/pic_web_search.py (--years 0 全刊会议 + TTL 缓存 + 429 熔断)"] --> S2
    S2 --> OUT["outputs/ideas_backlog.md (评估卡片、基线审计表与否决阈值)"]
```

### 核心特性

- **机制与冲突图谱（Mechanism & Conflict Atlas，`v1.4`）**：[`data/atlas/`](data/atlas/INDEX.md) 将种子库全部 228 条真实洞察归并浓缩为 1 份轻量总目录（`INDEX.md`）与 6 份分类手册（共 30 张机制卡，每类 5 张）。每张卡片均包含 **Conflict & Divergence Matrix**（显式保留不同路线/条件下的分歧结论与不可外推边界，避免平均化抹平矛盾）、**Cross-Domain Transfer Hooks**（跨方向迁移接口）及经离线 CI 逐一校验的真实数据库锚点 `[#id]`（`0` 悬空引用）。
- **宏观优先 + 两阶段解耦工作流（`v1.4`）**：模式 B 与自然语言隐式设计流程强制先读取全局图谱（`--atlas index` 及目标+相邻分类手册），再执行单篇 FTS5 细粒度检索，并将 **Stage 1（跨领域机制发散，不因制造流程不便过早否定构想）** 与 **Stage 2（冲突矩阵核查 + `pic_calc.py` 确定性核算 + `foundry_baselines.md` 基线审计 + 物理上界自检 Kill-Switch）** 显式分离；模式 A 遵循三层增量演进规则，通过 `--export-category --since-id` 低成本按批归并更新图谱。
- **六大方向均衡覆盖**：在 `source`、`modulator`、`passive`、`detector_sensor`、`nonlinear_quantum`、`compute_interconnect` 六大一级分类下各维护 222–241 篇同行评审期刊文献与 36–41 条结构化洞察（在 1,200 篇 2018–2026 专业顶刊基础上，新增 171 篇 *Nature*、*Science*、*Nature Communications*、*Nature Photonics*、*Science Advances*、*PRL* 等综合顶刊与奠基经典），由数据库覆盖率统计动态识别薄弱方向，不预设单一器件偏好。
- **零外部依赖本地检索与领域同义词扩展（`v1.1`）**：核心建库、全文检索、分类筛选与先例查重仅依赖 Python 3.9+ 标准库；内置集成光子学高频同义词词典（如 `TFLN / LNOI / lithium niobate / LiNbO3`、`SiN / Si3N4 / silicon nitride`、`MRR / microring / micro-ring`、`MZM / Mach-Zehnder / MZI` 等），自动展开为语法安全的 FTS5 `OR` 查询，并支持通过 `--no-expand` 切换为精确字面匹配。
- **确定性光子学核算工具（`v1.3`）**：内置纯标准库脚本 [`scripts/pic_calc.py`](scripts/pic_calc.py)（支持 `--json`），提供 `bragg`（严格区分全阻带与半阻带宽度并计算局域稀释因子 η<sub>local</sub> ≤ 1）、`eo`（Pockels 折射率/波长位移与参考 V<sub>π</sub>L）、`gain`（严格按 `1 cm⁻¹ = 4.342945 dB/cm` 互转并判定正增益裕量）及 `cavity`（FSR、Q 值、线宽与损耗一致性检查）四项核算，消除纯文本心算与单位换算误差。
- **外部 API 限流治理与降级披露（`v1.3`）**：外部文献脚本（`pic_web_search.py`、`fetch_openalex.py`、`fetch_oa_sections.py`）统一携带合规 `User-Agent`，支持通过环境变量 `OPENALEX_MAILTO`、`CROSSREF_MAILTO`、`S2_API_KEY` 配置礼貌池/密钥（零硬编码），并内置 `--delay` 节流、有界 `Retry-After` 指数退避、连续 `429` 快速熔断、`cache/` 本地 TTL 缓存及结构化源状态汇报（`ok` / `cached` / `rate_limited` / `timeout` / `error`）。
- **工艺与有源增益基线定量校验（`v1.1` / `v1.3`）**：[`data/foundry_baselines.md`](data/foundry_baselines.md) 除覆盖 SOI、SiN、TFLN、InP 四大无源/调制平台外，还并列整理 III-V 外延 MQW/QD、稀土掺杂、胶体量子点（CQD）与卤化物钙钛矿增益体系的泵浦方式、净增益量级与失效瓶颈，明确 **光致发光（PL）不等价于净光学增益**。模式 C 与自然语言隐式设计流程强制输出基线审计表与多物理场寄生耦合核查。
- **跨期刊全时段脱敏先例查重**：本地知识库聚焦 10 本主流期刊以保障信息密度，而查重脚本 `scripts/pic_web_search.py` **不设期刊白名单**，检索 OpenAlex 全量期刊与会议（覆盖 *Optics Communications*、*Applied Optics*、*IEEE PTL/PJ*、*MDPI*、*CLEO/OFC/ECOC* 等）及 arXiv `physics.optics`（可选 Crossref / Semantic Scholar），支持 `--years 0` 全时段查询。

### 六大方向与公开种子库分布

种子库 1,371 篇文献由两批公开核验期刊文献构成：① 10 本集成光子学主流专业期刊（*Nature Photonics*、*Optica*、*Light: Science & Applications*、*Laser & Photonics Reviews*、*ACS Photonics*、*Photonics Research*、*Optics Express*、*Optics Letters*、*Journal of Lightwave Technology*、*Nanophotonics*，2018–2026）共 **1,200 篇**；② 经 Crossref 与 OpenAIRE Graph 双源核验的 **171 篇**综合顶刊与领域奠基里程碑文献（1994–2025，平均被引 `291.5`，OA 占比 `80.7%`，涵盖 *Nature*、*Science*、*Nature Communications*、*Nature Photonics*、*Nature Electronics*、*Science Advances*、*Optica*、*PRL* 等）：

| 一级分类 (`category`) | 覆盖范围 | 文献底池 | OA 占比 | 平均被引 | 已读 OA 章节 | 瓶颈 (`problems`) | 结构化洞察 (`insights`) | 待抽取 (`pending`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`source`** | 片上光源（III-V 混合、稀土掺杂、微腔/外腔/DFB/DBR 激光器） | 228 | 70% | 53.9 | 14 | 37 | 37 | 178 |
| **`modulator`** | 光调制器（MZM、MRM、EAM、慢光/行波/声光/混合调制器） | 223 | 60% | 69.2 | 12 | 38 | 38 | 173 |
| **`passive`** | 无源波导与光路调控（光栅/端面耦合、AWG、SWG、弯曲/交叉、光开关） | 241 | 58% | 59.3 | 12 | 41 | 41 | 191 |
| **`detector_sensor`** | 光电探测与片上传感（高速 Ge/2D/CQD 探测器、片上光谱仪、OPA/LiDAR） | 226 | 58% | 59.0 | 8 | 37 | 37 | 176 |
| **`nonlinear_quantum`** | 非线性与量子光子学（Kerr/EO 孤子光频梳、SHG/OPO、量子光子芯片） | 222 | 69% | 75.9 | 24 | 39 | 39 | 172 |
| **`compute_interconnect`** | 光计算、光互连与封装（ONN/SNN/储层计算、CPO、光电协同封装） | 231 | 73% | 84.2 | 15 | 36 | 36 | 181 |
| **合计** | **六大方向均衡分布** | **1,371** | **64.6%** | **66.8** | **85** | **228** | **228** | **1,071** |

> **底池覆盖边界说明**：1,371 篇种子库反映主流集成光子与综合顶刊的常规发文分布，对新兴溶液法增益介质（如胶体量子点 CQD、卤化物钙钛矿）的本地沉淀偏稀。开展相关方向调研时，建议结合 `scripts/fetch_openalex.py` 增量补充并配合 `scripts/pic_web_search.py --years 0` 执行跨源检索。

---

## 二、质量控制与文献查重机制

1. **四要素结构化入库校验**：`scripts/import_insights.py` 在写入数据库前强制校验每条洞察包含 `conflict`（物理冲突/工程折中）、`mechanism`（具体结构或物理机理）、`quant_gain`（相较基准方案的定量提升，无具体数值时标注 `qualitative`；综述文献仅在给出明确性能上限时入库并标注 `(Review)`）及 `boundary`（适用平台、波段与失效边界）。
2. **合法 OA 章节提取与摘要自动降级**：`scripts/fetch_oa_sections.py` 仅对 `is_oa = 1` 且带合法开放获取链接或 arXiv 源的文献提取 3 个核心章节（`[SOURCE: OA_FULLTEXT]`）；非开放获取或受限链接绝不绕过访问控制，自动回退至数据库摘要（`[FALLBACK: ABSTRACT_ONLY]`），入库严格标记 `read_depth = "abstract"` 及 `Abstract-only limit`。
3. **多同义词全时段脱敏查重**：模式 B 终审与模式 C 评估要求执行不少于 2 组不同同义词或机理组合的 `--years 0` 检索；禁止给出“绝对首创 / 未见发表”等绝对化结论，须完整列出检索范围、检索词、最接近先例及 Google Scholar 人工复核检索式；外部查询仅使用脱敏后的通用英文术语。
4. **基线比对、否决阈值与校准评分**：保留方案均须参照 [`data/foundry_baselines.md`](data/foundry_baselines.md) 设定首轮仿真否决阈值（Kill-Switch），五维评分遵循校准标尺（`2.5–3.0` 常规可发表 / `3.5–4.0` 主流期刊竞争水平 / `4.5–5.0` 突破长期物理限制的少数方案）。

---

## 快速上手

### 1. 克隆仓库并初始化本地数据库

核心检索、建库与查重功能仅需 **Python 3.9+ 标准库**：

```bash
git clone https://github.com/2696326244zhang-ai/pic-insight.git
cd pic-insight

# 一键建表、导入 1,371 篇公开文献底池与 228 条洞察，并重建 FTS5 索引
python scripts/init_db.py --seed data/starter_seed.json.gz
```

> 仅在使用 `fetch_oa_sections.py` 解析合法 OA PDF 或使用可选工具 `ingest_local.py` 读取本地 PDF 时，需安装可选依赖：`pip install -r requirements.txt`（仅 `pymupdf`）。

### 2. 加载机制与冲突图谱及本地检索（0 Token）

```bash
# 宏观优先：查看 30 张机制卡全局目录与跨方向迁移映射表（无需先建库即可运行）
python scripts/pic_kb_client.py --atlas index

# 读取目标分类与相邻分类的机制与冲突手册（用于 Stage 1 发散与 Stage 2 冲突核查）
python scripts/pic_kb_client.py --atlas source,modulator

# 顺序输出全部 6 份分类手册并统计总字符数
python scripts/pic_kb_client.py --atlas all

# 查看六大方向覆盖率、OA 占比与待抽取数量
python scripts/pic_kb_client.py --stats

# 按关键词与分类检索洞察（默认开启 PIC 同义词自动扩展，如 LNOI 自动覆盖 TFLN / lithium niobate / LiNbO3）
python scripts/pic_kb_client.py -t insights -c modulator -q "LNOI" -n 5

# 关闭同义词扩展，执行精确字面匹配
python scripts/pic_kb_client.py -t insights -q "LNOI" --no-expand -n 5

# 按分类增量导出单篇洞察（id > N），便于模式 A 批量入库后归并更新图谱
python scripts/pic_kb_client.py --export-category source --since-id 180

# 导出待抽取文献（balanced 模式：高被引经典与 2024–2026 近期文献均衡混排）
python scripts/pic_kb_client.py --unextracted -c source --sort balanced -n 10
```

### 3. 确定性光子学核算、增量扩容与全时段脱敏查重

```bash
# 确定性物理核算（布拉格阻带与局域稀释、电光位移、增益阈值与单位换算、微腔 FSR/Q）
python scripts/pic_calc.py bragg --lambda-nm 1550 --neff 1.9 --ng 2.2 --kappa-cm 40 --lg-um 500 --le-um 500
python scripts/pic_calc.py gain --gamma-gain 0.08 --alpha-db-cm 10 --g-film-cm 40

# 可选外部学术 API 环境变量（绝不硬编码至脚本）
# export OPENALEX_MAILTO="your-email@institution.edu"
# export CROSSREF_MAILTO="your-email@institution.edu"
# export S2_API_KEY="your-semantic-scholar-key"

# 按分类补充最新主流期刊元数据与合法 OA 链接
python scripts/fetch_openalex.py --category passive --year-from 2024 --limit 20

# 按需提取少量合法 OA 章节片段（非 OA 或受限链接自动降级为摘要）
python scripts/fetch_oa_sections.py --category modulator --limit 5 --sort balanced

# 不限期刊与年份的全时段先例查重（内置本地 TTL 缓存与 429 熔断）
python scripts/pic_web_search.py "silicon nitride loaded lithium niobate slow light modulator" --years 0 --limit 8
```

---

## 主流 AI 编程工具快速接入

- **Claude Code**：将仓库（或 `SKILL.md`、`data/`、`db/`、`scripts/`）复制或软链接至 `.claude/skills/pic-insight/`，运行一次 `python scripts/init_db.py --seed data/starter_seed.json.gz` 即可使用。
- **Cursor**：在 `.cursor/rules/pic-insight.mdc` 中引用本仓库 `SKILL.md`，或在对话中直接输入 `@SKILL.md` 触发模式 A / B / C。
- **Windsurf / Cline / Google Antigravity**：打开仓库根目录作为工作区，在对话中引用 `SKILL.md` 并指明目标模式（例如：“按照 `SKILL.md` 的模式 C，先读取 `data/foundry_baselines.md` 对以下方案进行定量评估”）。

---

## 输出示例（模式 C 定量否决阈值 Kill-Switch）

以下折叠示例展示了模式 C 如何针对公开候选构想（*免刻蚀 LN 的 SiN 负载弱慢光 + 厚 BOX 免掏空 CL-TWE TFLN 调制器*）执行物理约束与工艺基线校验，识别效率折损风险并设定首轮仿真否决阈值：

<details>
<summary><strong>点击展开：模式 C 定量评估与 Kill-Switch 输出示例</strong></summary>

#### 1. 识别出的关键物理与工艺风险
1. **电光净效率乘积折损（Γ<sub>LN</sub> · S）**：在 1550 nm 波段，SiN 折射率（n ≈ 2.00）低于 X-cut TFLN（n<sub>e</sub> ≈ 2.14）。在不刻蚀 LN 的前提下仅靠上层 SiN 周期结构打开慢光带边，往往将 45%–55% 光场能量引入无电光效应的 SiN 层（Γ<sub>LN</sub> 由 ~75% 降至 35%–45%）。若 Γ<sub>LN</sub> 折损至原值的 0.55 倍而慢光因子为 1.6 倍，净因子 `0.55 × 1.6 = 0.88 < 1.0`，实际 V<sub>π</sub>L 反而劣于常规厚 BOX 直波导 TFLN 调制器（约 `1.25 V·cm`）。
2. **慢光散射放大（∝ n<sub>g</sub>²）与 DUV 容差**：一维带边模式场强局域于刻蚀 SiN 齿侧壁，背向散射按 (n<sub>g</sub> / n<sub>0</sub>)² 放大；`±10 nm` DUV 线宽偏差可导致 `5–8 nm` 带边频移，使工作波长落入阻带或偏离速度匹配区。
3. **未掏空厚 BOX 电极阻抗与衬底损耗**：增大分布电容 C<sub>RF</sub> 以匹配 n<sub>RF</sub> ≈ 3.8–4.0 会将特征阻抗 Z<sub>0</sub> = (L<sub>RF</sub> / C<sub>RF</sub>)<sup>1/2</sup> 拉低至 `30–38 Ω`（恶化 S<sub>11</sub>），且非高阻硅衬底在 40–67 GHz 将引入显著介电损耗。

#### 2. 首轮仿真定量否决阈值（Kill-Switch）

| 评估维度 | 首轮仿真校验指标 | 定量否决阈值（触及即终止或重构方案） |
| :--- | :--- | :--- |
| **Kill-Switch #1（电光净效率）** | 3D FDTD / MODE 仿真 M<sub>EO</sub> 与推挽 V<sub>π</sub>L | Γ<sub>LN</sub> · (n<sub>g</sub> / 2.2) &lt; 1.15 **或** 推挽 V<sub>π</sub>L &gt; 1.0 V·cm |
| **Kill-Switch #2（带宽与传输损耗）** | n<sub>g</sub> 波动 ≤ ±10% 的平坦窗口 Δλ<sub>flat</sub> 与损耗 | Δλ<sub>flat</sub> &lt; 15 nm **或** 计入粗糙度损耗 &gt; 3.0 dB/cm |
| **Kill-Switch #3（射频阻抗与衰减）** | HFSS / FEEM 仿真未掏空 HR-Si + 厚 BOX 上 CL-TWE | 在 n<sub>RF</sub> ∈ [3.6, 4.0]、Z<sub>0</sub> ∈ [45, 55] Ω 下：α<sub>RF</sub>(50 GHz) &gt; 0.8 dB/mm **或** S<sub>11</sub> &gt; −12 dB |

#### 3. 评分校准与可行改进方向
- **校准评分**：综合评分由未校准的 `4.5 / 5.0` 修正为 **`3.7 / 5.0`**（创新性 `3.8` / 仿真可行性 `4.2` / 指标竞争力 `3.5` / 工艺容差 `3.2` / 投入产出比 `3.8`）。
- **改进方向**：① 采用极薄高折射率负载层（60–90 nm a-Si / TiO<sub>2</sub>）或侧置双条 SiN 加载以保持 Γ<sub>LN</sub> &gt; 60%；② 采用啁啾/变迹或耦合双周期色散工程化慢光获取 `>30 nm` 平坦窗口；③ 在高阻硅（HR-Si ≥ 5 kΩ·cm）上采用分节感性高阻桥与周期电容加载协同提升 L<sub>RF</sub> 与 C<sub>RF</sub>，将 Z<sub>0</sub> 维持在 `48–52 Ω`。

</details>

---

## 三、仓库目录结构

```text
pic-insight/
├── SKILL.md                    # Agent Skill 协议定义（六大分类、四要素标准、G01-G06、评审约束与三模式路由）
├── README.md                   # 英文主文档（默认首页）
├── README_ZH.md                # 简体中文文档
├── CHANGELOG.md                # 版本更新日志（Keep a Changelog 规范）
├── LICENSE                     # MIT License
├── requirements.txt            # 可选 PDF 解析依赖说明（核心检索与建库零第三方依赖）
├── .gitignore                  # 忽略本地 SQLite 运行库、临时切片、PDF 与私有输出
├── .github/
│   └── workflows/
│       └── ci.yml              # 离线 GitHub Actions CI（语法、建库、pic_calc、同义词与图谱锚点完整性校验）
├── data/
│   ├── atlas/                  # 模块化机制与冲突图谱（INDEX.md + 6 份分类手册，共 30 张机制卡）
│   │   ├── INDEX.md            # 全领域机制总目录与高频跨方向迁移映射表
│   │   ├── source.md           # SRC-01..SRC-05 机制与冲突卡
│   │   ├── modulator.md        # MOD-01..MOD-05 机制与冲突卡
│   │   ├── passive.md          # PAS-01..PAS-05 机制与冲突卡
│   │   ├── detector_sensor.md  # DET-01..DET-05 机制与冲突卡
│   │   ├── nonlinear_quantum.md    # NLQ-01..NLQ-05 机制与冲突卡
│   │   └── compute_interconnect.md # CMP-01..CMP-05 机制与冲突卡
│   ├── foundry_baselines.md    # SOI / SiN / TFLN / InP 及有源增益介质工艺与物理基线参考表
│   └── starter_seed.json.gz    # 公开种子库（1,371 篇文献元数据+摘要、228 瓶颈、228 结构化洞察）
├── db/
│   └── schema.sql              # SQLite + FTS5 数据库表结构与索引触发器
└── scripts/
    ├── init_db.py              # 初始化数据库、导入 .json/.json.gz 种子文件并重建 FTS5 索引
    ├── pic_calc.py             # 确定性光子学核算工具（bragg / eo / gain / cavity，零第三方依赖）
    ├── pic_kb_client.py        # 本地 FTS5 检索（含 PIC 同义词自动扩展）、覆盖率统计与均衡选样
    ├── fetch_openalex.py       # 通过 OpenAlex / arXiv 按六大分类抓取主流期刊元数据与 OA 链接（含缓存与熔断）
    ├── fetch_oa_sections.py    # 合法 OA 关键章节提取与非 OA/受限链接自动摘要降级脚本
    ├── import_insights.py      # 四要素校验与去重批量入库脚本（支持 .json / .json.gz）
    ├── pic_web_search.py       # 不限期刊白名单、支持 --years 0 全时段的脱敏先例查重脚本（含缓存与熔断）
    └── ingest_local.py         # 可选扩展工具：仅在显式指定 --source 时提取 PDF 前 2 页与结论页
```

---

## 四、版权与合规声明

- 本仓库及公开种子文件 [`data/starter_seed.json.gz`](data/starter_seed.json.gz) **仅包含公开文献元数据（DOI、标题、年份、期刊、被引数、合法 OA 链接）、公开摘要及浓缩后的结构化四要素洞察**，**不存储或分发任何受版权保护的论文 PDF 或完整原文**。
- `scripts/fetch_oa_sections.py` 严格遵守开放获取合规边界，不绕过任何出版商访问控制或付费墙；非开放获取文献或受限链接一律自动回退至摘要模式并如实标记 `read_depth = "abstract"`。
- 本项目由 **hudks**（[2696326244zhang-ai/pic-insight](https://github.com/2696326244zhang-ai/pic-insight)）开源维护，并由 **HORSSITE**（[@Horssite](https://github.com/Horssite)）共同参与 `v1.4.1` 种子文献库扩充，采用 [MIT License](LICENSE) 发布。
