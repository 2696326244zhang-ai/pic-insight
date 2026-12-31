# pic-insight

> **Integrated Photonics (PIC) Research Ideation, Structured Literature Insight Engine & Desensitized Prior-Art Checker**  
> An open-source Agent Skill & local SQLite+FTS5 knowledge engine built for integrated photonics researchers. Ships with a curated starter seed of **1,200 top-10 journal papers (2018–2026)**, **228 structured 4-element insights (85 legal OA half-fulltext + 143 abstract)** across **6 equal PIC domains**, and a venue-unrestricted all-time prior-art verification pipeline.

[![Release](https://img.shields.io/badge/release-v1.0-blue.svg)](#)
[![Python](https://img.shields.io/badge/python-3.9%2B%20(stdlib%20core)-brightgreen.svg)](#requirements)
[![Corpus](https://img.shields.io/badge/corpus-1%2C200%20papers%20%7C%20228%20insights%20%7C%2085%20OA%20fulltext-orange.svg)](#六大平权方向与-v10-公开种子库分布)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 一、项目定位与核心特性

通用科研 Agent 在集成光子学（Photonic Integrated Circuits, PIC）领域往往面临三大痛点：**泛泛而谈的“正确废话”、盲目乐观的“伪创新”（只查近 2 年顶刊而漏掉早年会议/小众期刊先例），以及忽视工艺容差与物理乘积权衡的“纸上器件”**。

`pic-insight` 是一套专为集成光子学设计的 **Agent Skill + 本地 SQLite/FTS5 文献洞察引擎**，核心特性如下：

- **六大方向完全平权**：不预设单一器件或材料偏好，`source`、`modulator`、`passive`、`detector_sensor`、`nonlinear_quantum`、`compute_interconnect` 六大方向各沉淀 200 篇顶刊底池与 36–41 条硬核洞察，研究盲区由数据库覆盖率动态识别。
- **零依赖核心检索（0 Token / 毫秒级）**：日常查库、按分类/材料平台过滤、统计盲区与拉取元数据/查重均仅依赖 Python 3.9+ 标准库。
- **开箱即用**：仓库附带 612 KB 公开种子库 [`data/starter_seed.json.gz`](data/starter_seed.json.gz)，一条命令即可在本地重建完整 SQLite + FTS5 知识库。
- **三大实战模式**：
  - **模式 A（领域摸底）**：统计覆盖率、梳理指定方向的高频物理瓶颈与 SOTA 指标。
  - **模式 B（定向破局）**：锚定本地 `problems`/`insights` → 强制交叉调用 `G01–G06` 集成光子学创新视角 → 过审稿人红线与脱敏查重 → 输出含定量 Kill-Switch 的候选方案并写入 `outputs/ideas_backlog.md`。
  - **模式 C（Idea 体检）**：以顶刊 Reviewer #2 视角对已有构想执行物理自检、全时段脱敏查重、3 条最致命拒稿意见、定量否决红线与可执行修改路径。

### 六大平权方向与 v1.0 公开种子库分布

种子库全部来源于 10 本集成光子学主流期刊（*Nature Photonics*, *Optica*, *Light: Science & Applications*, *Laser & Photonics Reviews*, *ACS Photonics*, *Photonics Research*, *Optics Express*, *Optics Letters*, *Journal of Lightwave Technology*, *Nanophotonics*，2018–2026）：

| 一级分类 (`category`) | 覆盖范围 | 顶刊底池 | OA 占比 | 平均被引 | 已读 OA 半全文 | 瓶颈 (`problems`) | 四要素洞察 (`insights`) | 剩余待抽 (`pending`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`source`** | 片上光源（III-V 混合、稀土掺杂、微腔/外腔/DFB/DBR） | 200 | 68% | 30.0 | 14 | 37 | 37 | 150 |
| **`modulator`** | 光调制器（MZM、MRM、EAM、慢光/行波/声光/混合调制） | 200 | 58% | 32.1 | 12 | 38 | 38 | 150 |
| **`passive`** | 无源波导与光路调控（光栅/端面耦合、AWG、SWG、弯曲/交叉、光开关） | 200 | 56% | 32.2 | 12 | 41 | 41 | 150 |
| **`detector_sensor`** | 光电探测与片上传感（高速 Ge/2D/CQD PD、片上光谱仪、OPA/LiDAR） | 200 | 55% | 32.6 | 8 | 37 | 37 | 150 |
| **`nonlinear_quantum`** | 非线性与量子光子学（Kerr/EO 孤子光频梳、SHG/OPO、量子光子芯片） | 200 | 66% | 45.4 | 24 | 39 | 39 | 150 |
| **`compute_interconnect`** | 光计算、光互连与封装（ONN/SNN/储层计算、CPO、光电协同封装） | 200 | 70% | 36.6 | 15 | 36 | 36 | 150 |
| **合计** | **六大方向完全平权** | **1,200** | **62.3%** | **34.8** | **85** | **228** | **228** | **900** |

---

## 二、防幻觉与防假创新架构

为了避免 AI 在科研调研中“胡编参数、夸大创新、漏检先例”，`pic-insight` 在数据层、推理层与查重层设置了四道硬约束：

1. **四要素反废话协议（写入硬校验）**  
   `scripts/import_insights.py` 强制校验每一条入库洞察必须同时具备四个非空字段：
   - `conflict`（物理冲突/悖论）
   - `mechanism`（具体结构/物理机理/公式）
   - `quant_gain`（对比 Baseline 的定量提升，无数字则诚实标注 `qualitative`；综述类仅含硬数据上限时允许入库并标 `(Review)`）
   - `boundary`（适用与失效边界、工艺/损耗/带宽约束）
2. **合法 OA 半全文 + 闭源自动降级混合架构（不断链、不脑补）**  
   `scripts/fetch_oa_sections.py` 严格遵守版权边界，仅对 `is_oa = 1` 且带合法 OA/arXiv 链接的论文按需抓取正文，自动剥离参考文献后仅提取 3 个高价值切片（引言痛点段 / 设计与工艺段 / 讨论与局限段），首行标注 `[SOURCE: OA_FULLTEXT]`；对闭源论文或抓取受限链接绝不绕过付费墙，也不丢弃论文，而是自动降级输出数据库摘要并标注 `[FALLBACK: ABSTRACT_ONLY]`，下游入库严格标记 `read_depth = "abstract"` 及 `Abstract-only limit`。
3. **防假创新全时段脱敏查重（不限刊、不限年、多同义词）**  
   本地知识库仅收顶刊以保证洞察密度，但查重脚本 `scripts/pic_web_search.py` **刻意不设顶刊白名单**，全量检索 OpenAlex 全部期刊与会议（覆盖 *Optics Communications*, *Applied Optics*, *IEEE PTL/PJ*, *MDPI*, *CLEO/OFC/ECOC* 等）及 arXiv `physics.optics`：
   - 支持 `--years 0` 全时段检索（默认 `--years 10`，可选 `--years 2`）；
   - 模式 B 终审与模式 C 体检强制执行 **≥ 2 组不同同义词/机制组合的 `--years 0` 检索**（如同时覆盖 `TFLN`/`LNOI`/`lithium niobate`、`SiN`/`Si3N4`、`slow light`/`Bragg`）；
   - 严禁断言“100% 未发表 / 绝对首创”，必须输出检索范围、实际检索词、最接近先例以及 **1–2 条可直接复制到 Google Scholar 人工复核的检索式**；
   - 隐私保护：外部查询仅允许提交脱敏后的通用英文技术术语，禁止拼接未公开构想或敏感参数组合。
4. **审稿人防乐观机制（Kill-Switch + 防通胀标尺）**  
   每个通过红线的 Idea 必须单列 **「最致命短板与定量否决红线（Kill-Switch）」**，明确首轮仿真一旦低于何种阈值即果断放弃；5 维评分强制按 `2.5–3.0`（常规可发）/ `3.5–4.0`（顶刊有力竞争者）/ `4.5–5.0`（极少数范式突破）防通胀标尺打分。

---

## 三、3 分钟快速上手

### 1. 克隆仓库并一键初始化知识库

核心功能仅需 **Python 3.9+ 标准库**（无需安装任何第三方包即可完成建库、查库、OpenAlex 拉取与全时段查重）：

```bash
git clone https://github.com/2696326244zhang-ai/pic-insight.git
cd pic-insight

# 一条命令建表、导入 1,200 篇公开底池 + 228 条四要素洞察，并重建 FTS5 全文索引
python scripts/init_db.py --seed data/starter_seed.json.gz
```

> 如需使用 `fetch_oa_sections.py` 解析合法 OA PDF，或使用可选工具 `ingest_local.py` 读取本地 PDF，请安装可选依赖：`pip install -r requirements.txt`（仅 `pymupdf`）。

### 2. 验证本地知识库检索（0 Token / 毫秒级）

```bash
# 查看六大平权方向覆盖率总表
python scripts/pic_kb_client.py --stats

# 按关键词 + 分类检索四要素洞察（SQLite FTS5）
python scripts/pic_kb_client.py -t insights -c modulator -q "slow light OR traveling wave" -n 5

# 导出待抽取的高价值论文（默认 balanced：一半高被引经典 + 一半 2024–2026 最新顶刊）
python scripts/pic_kb_client.py --unextracted -c source --sort balanced -n 10
```

### 3. 增量扩容与脱敏全时段查重

```bash
# 按需向指定分类补充最新顶刊元数据与 OA 链接（支持 6 大分类任选）
python scripts/fetch_openalex.py --category passive --year-from 2024 --limit 20

# 按需抓取少量合法 OA 三切片（闭源或抓取失败自动降级摘要，绝不断链）
python scripts/fetch_oa_sections.py --category modulator --limit 5 --sort balanced

# 不限刊、不限年全时段脱敏先例查重（仅输入通用英文技术词）
python scripts/pic_web_search.py "silicon nitride loaded lithium niobate slow light modulator" --years 0 --limit 8
```

### 4. 在 IDE Agent 中触发模式 A / B / C

将本仓库的 [`SKILL.md`](SKILL.md) 加载到你的编程/科研 Agent（如 Antigravity、Cursor、Claude Code、Codex）后，可直接用自然语言触发三大模式：

- **模式 A（领域摸底）**：`使用 pic-insight 的模式 A，统计当前 modulator 与 passive 分类的高频物理瓶颈与 SOTA 指标。`
- **模式 B（定向破局）**：`使用 pic-insight 的模式 B，围绕“片上高集成度、低功耗光频梳或电光调制器”做一次定向破局，必须标注引用的本地 insight_id 并执行多组 --years 0 查重。`
- **模式 C（Idea 体检）**：`使用 pic-insight 的模式 C，帮我以顶刊 Reviewer #2 视角体检这个构想：[简述通用物理机制与平台]，给出 3 条最致命拒稿意见、定量 Kill-Switch 和修改路径。`

---

## 四、真实效果演示（Showcase：模式 B 破局 → 模式 C 狠辣体检）

以下为本引擎在公开通用命题上完整实测的闭环案例，展示 `pic-insight` 如何**先结合本地库提出交叉方案，再用审稿人防乐观机制把虚高评分打回原形并给出定量止损线**。

### 第 1 步：模式 B（定向破局）生成候选方案与淘汰记录

- **公开命题**：在 TFLN / 硅基混合平台上，如何突破电光调制器“低 $V_\pi L$ / 高带宽”与“紧凑尺寸 / 低插损 / 工艺容差”的经典折中？
- **红线当场毙掉的初版想法**：*非厄米近金属低损通道 + 1 mm 驻波电极紧耦合 TFLN 调制器* → 触发物理自洽性与工艺红线（局域损耗 `10⁻² dB/μm` 在 `0.5–1 mm` 仍产生 `5–10 dB` 吸收插损，且亚百纳米电极间隙抬高高频趋肤电阻、拉垮高 $Q$ 驻波增益）。
- **初版推荐候选 Idea 1**：*免刻蚀 LN 的 SiN 负载弱慢光 + 厚 BOX 免掏空容性加载行波（CL-TWE）TFLN 调制器*（交叉视角 `G01 + G03 + G04 + G05`）：试图用免刻蚀 LN 上层 DUV 刻蚀 SiN 弱慢光将 $n_g$ 温和抬升至 `3.6–4.0`，反向匹配厚 BOX 未掏空硅衬底上 CL-TWE 电极固有的高微波折射率 $n_{\text{RF}}$。
  - 早期无防通胀标尺时，该方案获得了虚高的 **`4.5 / 5.0`** 综合评分。

### 第 2 步：模式 C（Reviewer #2 体检）揪出致命陷阱并压回 `3.7 / 5.0`

启用升级后的模式 C 对该方案逐项拷问，直接暴露出 3 条致命审稿人拒稿意见：

1. **核心物理乘积陷阱（$\Gamma_{\text{LN}} \cdot S$ 净收益可能倒挂）**：1550 nm 下 SiN 折射率（$n \approx 2.00$）低于 X-cut TFLN（$n_e \approx 2.14$）。为在免刻蚀 LN 上靠上层 SiN 齿打开慢光带边，可能把 **45%–55% 光场能量吸进无电光效应的 SiN 中**（$\Gamma_{\text{LN}}$ 从 ~75% 跌至 35%–45%）。若 $\Gamma_{\text{LN}}$ 打 0.55 折、慢光仅放大 1.6 倍，净收益 $0.55 \times 1.6 = 0.88 < 1.0$——反而不如普通直波导刻蚀 TFLN（`1.25 V·cm`），且存在向连续 LN 平板的横向漏模风险。
2. **慢光背向散射（$\propto n_g^2$）与 DUV 带边漂移**：1D 光栅带边场强局域在被刻蚀的 SiN 齿侧壁，背向散射按 $(n_g/n_0)^2$ 放大；`±10 nm` DUV 线宽偏差可使带边平移 `5–8 nm`，令工作波长跌入阻带或掉出慢光区。
3. **高 $n_{\text{RF}}$ 并非免费午餐**：在厚 BOX 未掏空硅衬底上强拉分布电容 $C_{\text{RF}}$ 以匹配 $n_{\text{RF}} \approx 3.8\text{--}4.0$，会把特征阻抗 $Z_0 = \sqrt{L_{\text{RF}}/C_{\text{RF}}}$ 拽低至 `30–38 Ω`（恶化 $S_{11}$），且非高阻硅衬底在 40–67 GHz 会引入显著微波介电损耗。

**自动生成的 3 条首轮仿真定量否决红线（Kill-Switch）**：

| 否决项 | 首轮仿真指标 | 定量否决红线（触碰即放弃或重构） |
| :--- | :--- | :--- |
| **Kill-Switch #1（电光净收益）** | 3D FDTD / MODE 计算 $\mathcal{M}_{\text{EO}}$ 与推挽 $V_\pi L$ | 若 $\Gamma_{\text{LN}} \cdot (n_g / 2.2) < 1.15$ 或模拟 $V_\pi L > 1.0\text{ V}\cdot\text{cm}$，**直接毙掉** |
| **Kill-Switch #2（带宽与慢光损耗）** | $n_g$ 波动 $\le \pm 10\%$ 平坦窗口 $\Delta\lambda_{\text{flat}}$ 与慢光段损耗 | 若 $\Delta\lambda_{\text{flat}} < 15\text{ nm}$ 或含粗糙度损耗 $> 3.0\text{ dB/cm}$，**直接毙掉或改架构** |
| **Kill-Switch #3（射频阻抗与损耗）** | HFSS / FEEM 仿真未掏空 HR-Si + 厚 BOX 上 CL-TWE | 若在 $n_{\text{RF}} \in [3.6, 4.0]$、$Z_0 \in [45, 55]\ \Omega$ 下 $\alpha_{\text{RF}}(50\text{ GHz}) > 0.8\text{ dB/mm}$ 或 $S_{11} > -12\text{ dB}$，**放弃未掏空方案** |

**防通胀标尺校准结果与抢救路径**：
- 5 维评分从 **`4.5 / 5.0`** 理性回调至 **`3.7 / 5.0`**（创新性 `3.8` / 仿真可行性 `4.2` / 指标竞争力 `3.5` / 工艺容差 `3.2` / ROI `3.8`）。
- 同步给出 3 条可执行重构路径：① 改极薄高折射率负载层（60–90 nm a-Si/TiO₂）或双条侧置 SiN 保住 $\Gamma_{\text{LN}} > 60\%$；② 改啁啾/变迹或耦合双周期色散工程化慢光换取 `>30 nm` 平坦窗口；③ 在高阻硅（HR-Si $\ge 5\text{ k}\Omega\cdot\text{cm}$）上用感性高阻桥 + 细指电容加载同步拉高 $L_{\text{RF}}$ 与 $C_{\text{RF}}$，把 $Z_0$ 稳锁在 `48–52 Ω`。

---

## 五、仓库目录结构

```text
pic-insight/
├── SKILL.md                    # Agent Skill 主协议（六大平权分类 / 四要素 / G01-G06 / 审稿人红线 / 三模式路由）
├── README.md                   # 项目说明、架构文档与 Showcase
├── LICENSE                     # MIT License
├── requirements.txt            # 可选 PDF 解析依赖说明（核心功能 0 第三方依赖）
├── .gitignore                  # 忽略本地 SQLite 运行库、临时切片、PDF 与私有输出
├── data/
│   └── starter_seed.json.gz    # v1.0 公开种子库（1,200 篇顶刊元数据+摘要、228 瓶颈、228 四要素洞察）
├── db/
│   └── schema.sql              # SQLite + FTS5 数据库表结构与自动索引触发器
└── scripts/
    ├── init_db.py              # 一键建库、导入 .json/.json.gz 种子库并重建 FTS5 索引
    ├── pic_kb_client.py        # 本地 0-Token FTS5 检索、覆盖率统计与待抽论文均衡选样
    ├── fetch_openalex.py       # 免费调用 OpenAlex/arXiv 按六大平权分类高纯度拉取顶刊元数据与 OA 链接
    ├── fetch_oa_sections.py    # 合法 OA 三切片按需提取 + 闭源/受限自动降级摘要脚本
    ├── import_insights.py      # 四要素硬校验与去重批量入库脚本（支持 .json / .json.gz）
    ├── pic_web_search.py       # 不限刊白名单、支持 --years 0 全时段的脱敏先例查重脚本
    └── ingest_local.py         # 可选扩展工具：仅在用户显式传入 --source 时轻量提取 PDF 前 2 页与结论页
```

---

## 六、版权与合规声明

- 本仓库及公开种子库 [`data/starter_seed.json.gz`](data/starter_seed.json.gz) **仅存储公开文献元数据（DOI、标题、年份、期刊、被引数、合法 OA 链接）、公开摘要以及高度浓缩的结构化四要素洞察**，**不分发任何受版权保护的论文 PDF 或完整原文**。
- `scripts/fetch_oa_sections.py` 严格遵守开放获取合规边界，绝不绕过任何出版商付费墙、反爬或访问控制机制；非 OA 论文或受限链接一律自动降级为摘要模式并诚实标记 `read_depth = "abstract"`。
- 本项目由 **hudks**（[2696326244zhang-ai/pic-insight](https://github.com/2696326244zhang-ai/pic-insight)）开源维护，采用 [MIT License](LICENSE) 发布。
