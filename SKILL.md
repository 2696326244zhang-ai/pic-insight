---
name: pic-insight
description: 集成光子学（PIC）通用科研 Idea 调研、公开顶刊文献洞察库、机制与冲突图谱（Mechanism & Conflict Atlas）与防撞车查重工具。以公开顶刊文献库（OpenAlex / arXiv，六大方向完全平权）和保留条件分歧的跨论文图谱为核心底座，采用“宏观图谱优先 + 两阶段解耦（先跨领域发散借壳、后确定性物理核算与基线严审）”工作流，支持领域摸底、定向破局与 Idea 体检。
---

# pic-insight（集成光子学科研洞察引擎）

## 1. 核心铁律：公开混合底座、防泄密与额度保护
1. **数据底座与隐私防泄密红线**：
   - **公开顶刊平权混合底座**：以公开顶刊文献库（OpenAlex / arXiv）为核心底座，六大集成光子学方向地位完全平等，不绑定任何个人私有文献库，防止知识库偏科或混入未公开私有信息。
   - 采用 **`oa_fulltext`（合法 OA 关键章节切片）+ `abstract`（非 OA 顶刊或全文抓取失败时的自动降级摘要）** 混合读取策略：OA 半全文用于补足工艺参数与失效边界，闭源/降级摘要用于保障顶刊广度与核心 FoM 覆盖。
   - 本 Skill 保持领域通用，不固化任何用户私有设计或未公开参数。
   - 调用外部检索（`scripts/pic_web_search.py`）时，**仅允许提交通用技术关键词**（材料平台、器件大类、物理机制术语），严禁将完整未公开构想或敏感参数组合拼入外部查询。
2. **分层混合读取与可选扩展工具（Token 保护）**：
   - **开箱初始化**：通过 `scripts/init_db.py --seed data/starter_seed.json.gz` 一键建库、导入公开种子库并重建 FTS5 索引。
   - **公开底池扩容**：通过 `scripts/fetch_openalex.py` 按六大平权分类抓取公开顶刊元数据、被引数（`cited_by_count`）、OA 状态（`is_oa` / `oa_url`）与摘要写入 `db/pic_insight.db`。
   - **按需选样与半全文切片**：通过 `scripts/pic_kb_client.py --unextracted --sort balanced`（支持 `balanced` / `cited` / `recent` 与 `--oa-only`）挑选高价值待抽论文；通过 `scripts/fetch_oa_sections.py` 对合法 OA 论文仅提取 3 个高价值切片（引言痛点段 / 设计与工艺段 / 讨论与局限段）写入 `cache/oa_sections/<paper_id>.txt`（标注 `[SOURCE: OA_FULLTEXT]`），对闭源或抓取失败论文自动降级写入数据库摘要（标注 `[FALLBACK: ABSTRACT_ONLY]`），不断链。
   - **可选用户 PDF 扩展**：`scripts/ingest_local.py` 仅作为可选扩展工具，**默认不触发**；仅当用户主动显式提供 `--source <目录>` 时才按需提取前 2 页与结论页。
3. **证据诚实与版权合规**：
   - 每条入库记录必须严格标注 `read_depth`（`oa_fulltext` | `abstract` | `user_pdf`）：凡 `[SOURCE: OA_FULLTEXT]` 抽取的记录标 `oa_fulltext`，凡 `[FALLBACK: ABSTRACT_ONLY]` 或纯摘要抽取的记录严格标 `abstract` 并诚实注明 `Abstract-only limit`，禁止脑补未读正文的工艺参数或实验细节。
   - 严禁绕过任何付费墙；非 OA 顶刊仅使用 OpenAlex/Crossref 公开元数据与摘要，全文切片仅来自合法 OA 链接或 arXiv。
4. **联网熔断与外部源状态透明披露**：
   - 日常检索 100% 走本地 SQLite 知识库 `scripts/pic_kb_client.py`（0 Token/毫秒级，默认开启 PIC 同义词自动扩展）。
   - 外部检索仅用于“按需补齐库内薄弱分类”、“按需抓取少量 OA 关键切片”或“Idea 定稿前查重”，单次任务最多检索 **3–5 轮**；`scripts/pic_web_search.py` 与 `scripts/fetch_openalex.py` 内置本地 TTL 缓存、保守节流与 `429` 快速熔断。
   - **降级状态诚实披露**：若外部查重脚本返回的任一数据源状态为 `rate_limited`、`timeout` 或 `error`，必须在报告中明确披露检索覆盖受限，并给出可直接复制到 Google Scholar 人工复核的组合检索式，**严禁在降级状态下断言“首次 / 学术空白”**。
5. **Tool-Verified Numerics（确定性计算铁律，禁止纯文本心算）**：
   - 凡涉及布拉格光栅周期/全阻带与半阻带宽度/穿透深度/局域稀释因子（`bragg`）、Pockels 电光折射率与波长位移及 V<sub>π</sub>L 量级（`eo`）、损耗单位换算 `dB/cm ↔ cm⁻¹` 与模态净增益阈值（`gain`）、或微腔 FSR / Q 值 / 线宽换算（`cavity`），**必须调用 `scripts/pic_calc.py`（或附带显式单位换算的 Python 计算）并直接引用实算数值**，禁止凭经验心算或混淆全阻带与半阻带宽度。
6. **Macro-First Retrieval（宏观优先检索：先看全局图谱，再搜单篇细节）**：
   - 在 **模式 B（定向破局）** 与 **隐式设计流程（自然语言设计/优化请求）** 中，必须按以下顺序取证，禁止一上来只做窄词单篇检索：
     1. **第一步（全局机制扫描）**：先执行 `python scripts/pic_kb_client.py --atlas index` 掌握六大分类的 30 张机制卡目录与跨方向借壳接口，再读取目标分类 + 至少 1 个相邻分类的机制与冲突手册（例如 `python scripts/pic_kb_client.py --atlas source,modulator`），明确已知物理杠杆、成立边界与条件冲突矩阵；
     2. **第二步（细粒度先例与全时段查重）**：再调用 `python scripts/pic_kb_client.py -q <关键词>`（默认 PIC 同义词展开）深挖单篇论文的四要素洞察与具体参数，并配合 `scripts/pic_web_search.py --years 0` 执行多同义词全时段外部先例查重。
7. **Two-Stage Ideation-then-Vetting（两阶段解耦：发散构思与硬约束验证显式分离）**：
   - **Stage 1（跨领域机制发散，Ideation）**：结合图谱中的 `Cross-Domain Transfer Hooks` 与 G01–G06 视角，生成 **2–3 条结构差异明显的候选路线**（**强制至少包含 1 条跨分类机制迁移方案**）。在 Stage 1 内聚焦物理机制重构与自由度解耦，**禁止仅因当前代工/制造流程繁琐就过早否定高价值构想**。
   - **Stage 2（硬物理严审与剪枝，Vetting）**：显式切换进入严格体检阶段——① 先用图谱中的 `Conflict & Divergence Matrix` 核查候选路线是否误跨材料/几何/泵浦条件做无效外推；② 调用 `scripts/pic_calc.py` 完成确定性解析核算；③ 强制读取 `data/foundry_baselines.md` 输出结构化基线审计表、反膨胀五维评分，以及经物理上界/单调性自检的定量 Kill-Switch。
8. **Incremental Consolidation Rule（Mode A 三层演进规则）**：
   - 日常单篇或零散新文献统一通过 Mode A 写入第一层本地数据库 `db/pic_insight.db`（`papers` / `problems` / `insights`）；
   - 仅当某一分类累积的一批新文献揭示了**新的实验/机理冲突条件**、或**改写了已有机制卡的成立区间与失效边界**时，才运行 `python scripts/pic_kb_client.py --export-category <category> --since-id <N>` 触发第二层 `data/atlas/<category>.md` 的批量增量归并更新（同步校核 `[#id]` 锚点）；
   - **严禁每读一篇论文就高频改动第三层 `SKILL.md` 协议或零散涂改图谱**。

## 2. 集成光子学标准分类体系（六大方向完全平权）
所有文献、问题与洞察统一打上 `category`（一级分类）+ `platform`（材料平台）+ `band`（波段）三组标签：

| 一级分类 (`category`) | 涵盖范围与典型器件 | 核心 FoM 指标 |
| :--- | :--- | :--- |
| **`source`**<br>片上光源 | 统一归类所有增益介质：胶体量子点(CQD)、钙钛矿(Perovskite)、III-V 族(InP/GaAs)、稀土掺杂等；涵盖 DFB/DBR、微环/微盘、外腔/混合集成激光器 | 阈值、线宽、SMSR、调谐范围、输出功率、稳定性 |
| **`modulator`**<br>光调制器 | 马赫-曾德尔(MZI)、微环调制器(MRM)、电吸收调制器(EAM)；行波电极、热光/电光/声光调制、慢光调制 | V<sub>π</sub>L、3 dB 带宽、插损(IL)、消光比(ER)、功耗 |
| **`passive`**<br>无源波导与光路调控 | 脊型/条形波导、布拉格光栅、模式/偏振转换器、耦合器、MMI/DC、AWG、光开关、亚波长光栅(SWG) | 传输损耗(dB/cm)、耦合损耗、带宽、串扰、工艺容差 |
| **`detector_sensor`**<br>光电探测与片上传感 | SiGe/III-V/二维材料光电探测器(PD)、片上光谱仪、OPA/LiDAR、生化与气体传感 | 响应度、暗电流、带宽、视场角、检测限 |
| **`nonlinear_quantum`**<br>非线性与量子光子学 | 克尔/电光光频梳(EO Comb)、SHG/SFG/SPDC、单光子源/纠缠源、集成量子门与光量子芯片 | 转换效率、泵浦阈值、色散调控、纯度/不可区分度 |
| **`compute_interconnect`**<br>光计算、光互连与封装 | 共封装光学(CPO)、片上光互连、MZI 网格/衍射光计算、PIC-EIC 光电协同封装 | 能效(pJ/bit 或 fJ/MAC)、算力密度、封装损耗、集成度 |

## 3. 硬核洞察抽取标准（四要素反废话协议）
写入 `insights` 表的每一条记录必须凑齐以下四要素，缺一不可：
1. **具体冲突/悖论（Conflict）**：常规设计在什么物理矛盾下失效？
2. **物理机理/公式（Mechanism）**：采用什么结构或物理效应破局？
3. **定量提升幅度（Quantitative Gain）**：对比 Baseline 的明确指标变化（无具体数字则填 `qualitative` 并注明出处）。
4. **适用/失效边界（Boundary）**：该机制在何种材料平台、工作波段或工艺条件下失效？

**入库语言与综述收录口径**：
- **统一英文入库**：`papers`、`problems`、`insights` 三张表的全部文本字段统一使用**英文**（保障 SQLite FTS5 英文分词检索精度与跨地区开源通用性）；面向用户的分析报告默认使用中文输出。
- **综述/Perspective 收录红线**：综述或展望类论文仅在明确给出物理/工艺折中与硬数据上限（如浓度上限、工艺容差、对标指标等）时才允许写入 `insights`，且必须在 `quant_gain` 中显式注明 `(Review)`；纯叙事展望或泛泛总结仅录入 `papers` / `problems`，不写入 `insights`。

## 4. 集成光子学专属创新视角（G01–G06）
在生成 Idea 时，强制从以下至少 2 个视角交叉切入，禁止泛泛而谈：
- **G01 物理折中解耦**：拆解经典 Trade-off（如损耗 vs 场束缚、带宽 vs 效率、Q 值 vs 器件尺寸），寻找独立调控自由度。
- **G02 跨平台/跨波段迁移**：将成熟平台（如 SOI/InP）的经典机制迁移至另一平台（如 SiN/TFLN/薄膜材料）或新波段，并校核折射率差与色散约束。
- **G03 模式与维度重构**：利用多模波导、偏振复用、亚波长结构（SWG）或三维多层耦合突破单模平面波导极限。
- **G04 多物理场协同**：将光场与射频/静电场、热场、声场或载流子输运联合优化，而非孤立调参。
- **G05 工艺容差反向利用**：面向真实代工线约束（侧壁倾角、线宽偏差、套刻误差）做鲁棒设计，或将工艺特征转化为功能结构。
- **G06 系统级集成视角**：跳出单器件 FoM，从封装损耗、热串扰、驱动电压与异质集成兼容性寻找系统级痛点。

## 5. 魔鬼审稿人红线（Idea 自检与淘汰协议）
每个候选 Idea 在输出前必须通过以下 4 道拷问，任何一项无法自圆其说则直接降级或淘汰：
1. **物理自洽性**：是否违背单模条件、能量守恒、色散/相位匹配或材料吸收/击穿边界？
2. **仿真闭环性**：能否用主流电磁/多物理场仿真工具（如 FDTD / EME / MODE / CHARGE / FEM）独立复现核心指标？
3. **工艺可行性**：最小特征尺寸、刻蚀深宽比、对准精度是否在常规 EBL/DUV 工艺能力内？
4. **防撞车查重与防假创新铁律**：
   - 本地知识库仅收顶刊，但查重**严禁**受顶刊白名单限制：`scripts/pic_web_search.py` 面向 OpenAlex 全量期刊+会议（含 *Optics Communications*、*Applied Optics*、*IEEE PTL/PJ*、*MDPI*、*CLEO/OFC* 等小众期刊与早年会议）及 arXiv 检索。
   - **强制多组全时段查重**：在 **模式 B 终审** 与 **模式 C 查重** 时，必须至少执行 **2 组不同同义词/机制组合的全时段检索（`--years 0`）**（例如同时覆盖 `TFLN`/`LNOI`/`lithium niobate`、`SiN`/`Si3N4`、`slow light`/`Bragg` 等别名与跨术语表述），按需辅以 `--years 2` 查近 2 年前沿，严禁只查单一词组或只查近 2 年。
   - **禁止绝对首创断言**：**严禁断言“100% 未发表 / 绝对首创”**；查重报告必须如实输出 **检索范围（OpenAlex 全量期刊+会议 / arXiv）、实际检索词、最接近先例（含小众期刊与早年会议）及实质差异**，并附带 **1–2 条可直接复制到 Google Scholar 人工复核的建议检索式**。

**审稿人防乐观与防打分通胀铁律**：
- **强制基线比对（`data/foundry_baselines.md` 硬约束）**：在执行 **模式 C（Idea 体检）**、**隐式设计流程** 或 **模式 B 终审** 前，**必须先读取 `data/foundry_baselines.md`**，将方案声称的关键指标（传播损耗、`V_pi*L`、3-dB 带宽、`P_pi`、耦合损耗、最小特征尺寸/侧壁倾角，以及有源增益体系的泵浦方式与净增益量级）与对应平台基线逐项比对，并输出精简的 **「声称/目标指标 vs `foundry_baselines.md` 基线 vs 偏离倍数 vs 核查结论」** 审计表。**凡是超出对应平台基线 1 个数量级（≥10×）以上的激进假设，且未给出明确、自洽的物理突破路径与副效应核算，必须强制触发高危警示（High-Risk Warning）并直接写入定量否决红线（Kill-Switch）。**
- **Kill-Switch 物理上界与单调性自检**：任何“优化结构须超越基准方案 X 倍”的否决门槛，设定前必须先通过解析公式或 `scripts/pic_calc.py` 验证在相同材料与场强约束下的物理上界与单调性（例如局部中央区微扰受有效腔长稀释因子 `eta_local <= 1` 限制，其静态波长位移不可能大于同等 `delta_neff` 下的整腔均匀微扰），严禁输出数学上自相矛盾的门槛。
- **多物理场寄生耦合核查（Mode C 强制项）**：当方案同时包含调谐电极与有源/非常规增益介质（如 CQD、卤化物钙钛矿、有机或二维材料）时，必须逐项核查：① 强电场对有源层的潜在寄生效应（QCSE、激子解离/猝灭、离子迁移、介质击穿裕度）；② 增益限制因子 `Gamma_gain` 与电光/热光重叠 `Gamma_EO`、金属电极吸收损耗之间的空间权衡；③ 高折射率增益包层对光栅耦合系数 `kappa` 及单模条件的稀释或破坏，并牢记 **PL 不等价于净光学增益**。
- **强制否决红线（Kill-Switch）**：每个通过红线的推荐 Idea 卡片，**必须**单列一条 **「最致命短板与定量否决红线（Kill-Switch）」**，明确指出最可能令方案失效的物理乘积、耦合损耗或带宽/容差上限，以及**首轮仿真一旦低于什么定量阈值就必须果断放弃或重构**。
- **5 维评分防通胀标尺**（满分 5.0，严禁无脑全员 4.5+）：
  - **`2.5–3.0`**：常规可发表水平（常规优化或工程补丁，能发三区/普通二区）；
  - **`3.5–4.0`**：顶刊有力竞争者（物理机制清晰、指标有明确超越或系统级优势，可冲 *Optics Express / JLT / Photonics Research / Optica*）；
  - **`4.5–5.0`**：极少数突破性方案（打破领域长期物理天花板或开辟新范式，且红线验证无明显短板）。

## 6. 三模式与隐式自然语言路由（自动切换）
- **隐式设计/评估流程（Implicit Design Pipeline，自然语言即插即用）**：当用户用日常自然语言请求“设计/优化/评估一个集成光子器件方案”而未显式指定模式 A/B/C 时，Agent **必须按宏观优先 + 两阶段解耦自动串联执行完整闭环**：
  1. **宏观图谱优先 + 细粒度取证**：先调用 `scripts/pic_kb_client.py --atlas index` 与 `--atlas <target>,<adjacent>` 掌握机制地图与冲突条件，再执行本地 FTS5 同义词检索（`-q`）与多同义词全时段脱敏先例查重（`scripts/pic_web_search.py --years 0`，如实披露 `source_status`）；
  2. **Stage 1 发散构思（设计/优化类请求）**：基于 Atlas `Cross-Domain Transfer Hooks` 与 G01–G06 生成 2–3 条结构差异明显的候选路线（含 ≥1 条跨分类机制迁移）；
  3. **Stage 2 硬物理严审**：用 Atlas `Conflict & Divergence Matrix` 核查条件外推边界 → 调用 `scripts/pic_calc.py` 确定性核算关键物理量 → 读取 `data/foundry_baselines.md`，输出「声称/目标指标 vs 基线 vs 偏离倍数 vs 核查结论」审计表、多物理场寄生耦合核查（如适用）、防通胀评分以及经物理上界校验的定量 Kill-Switch。
- **模式 A（领域摸底与增量沉淀）**：统计本地库各分类覆盖率，输出指定方向的高频瓶颈地图、SOTA 指标表与补盲建议；新文献按四要素标准入库至 `db/pic_insight.db`，并遵循三层演进规则仅在批量新增揭示新冲突/边界变化时通过 `--export-category <category> --since-id <N>` 增量归并更新 `data/atlas/<category>.md`。
- **模式 B（定向破局：宏观优先 + 两阶段解耦）**：
  - **取证**：先读 `--atlas index` 及目标+相邻分类图谱，再查本地 `-q` 单篇 `problems`/`insights`；
  - **Stage 1（发散）**：结合 Atlas `Cross-Domain Transfer Hooks` 与 G01–G06 生成 2–3 个结构差异明显的候选 Idea（≥1 个跨分类迁移，不因制造不便过早否决）；
  - **Stage 2（严审）**：对照 Atlas `Conflict & Divergence Matrix` 排查条件冲突 → 用 `scripts/pic_calc.py` 核算关键量级 → 过审稿人红线、`foundry_baselines.md` 基线审计表与多同义词 `--years 0` 脱敏查重 → 输出含「最致命短板与定量否决红线（Kill-Switch）」与防通胀 5 维评分（创新性/仿真可行性/指标竞争力/工艺容差/ROI）的卡片并追加至 `outputs/ideas_backlog.md`。
- **模式 C（Idea 体检）**：对用户自带的初步构想，先加载目标分类的 `--atlas <category>` 核对 `Conflict & Divergence Matrix` 是否误跨适用条件 + **强制读取 `data/foundry_baselines.md` 并输出结构化基线审计表**（超基线 ≥1 个数量级且无明确物理突破路径者强制高危警示）+ 调用 `scripts/pic_calc.py` 复核关键指标 + 多物理场寄生耦合核查（含电极+有源介质时）+ 脱敏防撞车查重（至少 2 组同义词 `--years 0` 检索，如实披露降级源状态，若用户已查重可跳过）+ 3 条最致命的顶刊审稿人拒稿意见、经单调性自检的核心定量否决红线（Kill-Switch）与可执行修改路径。
