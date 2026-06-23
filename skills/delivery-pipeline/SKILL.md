---
name: delivery-pipeline
description: Use when a bid delivery task involves multiple steps that span source extraction, analysis, content generation, review, and final output. Provides structured pipeline planning, intermediate artifact persistence, progress tracking, and cross-session resumability. Triggers include "规划", "计划", "流水线", "多步骤交付", "提取文档", "中间产物", "进度追踪", "长期任务", "跨会话".
---

# Delivery Pipeline

## Purpose

本 skill 解决投标交付中的核心痛点：每次会话从零开始，反复用 Python 重新读取同一份文档，没有中间产物沉淀，没有长期执行视角。

它提供：
1. **任务规划** — 把交付目标拆解为有序步骤，明确每步的输入、输出、验收条件
2. **中间产物持久化** — 源文档提取一次，结果写入结构化文件，后续步骤直接引用
3. **进度追踪** — 用 pipeline manifest 记录每步状态，跨会话可恢复
4. **长期视角** — 经验沉淀到项目级文件，不依赖模型记忆
5. **深度推理** — 四类内容切分（指令/资料/内部记录/正文）→ 读者确认 → 反问机制 → 根逻辑推断 → 二元判断 → 物理客观校验
6. **丰田管理** — 用 3 定、5W2H、流程化、标准化、自动化驱动每个步骤
7. **防重复机制** — 思维链去重、Skill 缓存、上下文摘要、单轮单次约束、重复检测自动中断

## When to Use

- 投标交付任务涉及多个步骤（源文档提取→分析→内容生成→审查→最终输出）时
- 需要跨会话恢复的长期任务时
- 需要中间产物持久化（避免重复读取源文档）时
- 需要进度追踪和任务规划时
- 用户提到"规划"、"计划"、"流水线"、"多步骤交付"、"提取文档"、"中间产物"、"进度追踪"、"长期任务"、"跨会话"等关键词时
- 简单单步骤任务不需要使用本 skill，直接使用专项 skill 即可

---

## Deep Reasoning Layer（深度推理层）

### 核心原则：不盲从用户陈述

用户给出的任务描述往往是**表象**，不是**根逻辑**。pipeline 必须从上下文推断真正需求。

**推理流程：**
```
用户陈述 → 四类内容切分 → 读者确认 → 根逻辑推断 → 二元判断 → 反问/确认 → 物理客观校验 → 最终规划
```

### 推理步骤

**Step 0: 四类内容切分（最关键）**

> 📖 详见 [principles/content-boundary.md](../../principles/content-boundary.md)

收到任何输入后，**第一件事**是把内容切分为四类：任务指令、参考资料、内部工作记录、最终交付正文。只有最终正文可以写入成品，其余三类均为内部内容。

详细规则、反例和检查清单见 principles/content-boundary.md。

**Step 1: 读者确认（第二关键）**

> 📖 详见 [principles/reader-perspective.md](../../principles/reader-perspective.md)

在开始任何工作之前，必须明确回答：**这个成品是给谁看的？** 根据用户陈述线索判断最终读者和成品风格，线索不明确时必须反问用户。

详细读者判断矩阵和风格映射见 principles/reader-perspective.md。

**Step 2: 反问机制（需求模糊时强制触发）**

> 📖 详见 [principles/questioning-mechanism.md](../../principles/questioning-mechanism.md)

当最终读者、交付物类型、功能范围、业务场景不明确，或用户陈述有矛盾时，**必须反问用户**，不得自行猜测。每次反问不超过 3 个问题，用户回答后记录到 `decisions[]`。

详细触发条件、反问规则和推断标注见 principles/questioning-mechanism.md。

**Step 3: 根逻辑推断**

完成四类切分和读者确认后，再进行根逻辑推断。

不问"用户说了什么"，而问"用户真正需要什么"。

**推断框架：**
| 维度 | 问题 |
|---|---|
| 目标 | 用户最终要交付什么？给谁看？用于什么场景？ |
| 约束 | 有哪些硬性要求（格式、时间、资源）？ |
| 隐含 | 用户没说但必须满足的条件是什么？ |
| 矛盾 | 用户陈述内部是否有冲突？与上下文是否矛盾？ |
| 缺失 | 用户遗漏了什么关键信息？ |
| **读者** | **最终读者是谁？他们的关注点是什么？** |
| **边界** | **哪些内容是给模型的指令？哪些是给读者的正文？** |

**Step 4: 二元判断（OR/否）**

对每个关键推断进行二元判断，确保逻辑准确。

**判断模板：**
```
推断：[推断内容]
证据：[支持该推断的事实]
反证：[可能推翻该推断的事实]
判断：OR（成立） / 否（不成立）
置信度：高 / 中 / 低
若为"否"，替代推断：[替代方案]
```

**Step 5: 物理客观世界校验**

> 📖 详见 [principles/physical-validation.md](../../principles/physical-validation.md)

推理结果必须符合物理客观世界，不能是逻辑上成立但现实中不可能的结论。需通过物理规则、数学规则、信息论规则和业务逻辑硬约束四层校验。

详细四层校验体系、量化公式和反例见 principles/physical-validation.md。

**Step 6: 最终规划生成**

基于推理结果生成 pipeline 规划，而非基于用户字面陈述。

### 推理失败处理

当推理失败（推断被证伪）时：
1. 记录到 `exceptions[]`，级别 L2
2. 暂停 pipeline
3. 向用户说明推理过程和失败原因
4. 请求用户澄清或提供更多信息
5. 重新推理，更新规划

---

## Toyota Management Framework（丰田管理框架）

### 3定（整理、整顿、清扫）

应用到 pipeline 的每个步骤：

| 3定 | 应用 |
|---|---|
| **整理** | 区分必要和不必要的输入/产物。删除无用的 artifacts，只保留当前步骤需要的文件 |
| **整顿** | 产物文件有序存放，命名规范，路径清晰。artifacts/ 和 outputs/ 分离 |
| **清扫** | 每步完成后清理临时文件，更新 pipeline.json，确保状态干净 |

### 5W2H 分析

每个步骤执行前必须明确：

| 维度 | 问题 | pipeline 中的应用 |
|---|---|---|
| **What** | 做什么？ | 步骤名称和任务描述 |
| **Why** | 为什么做？ | 该步骤对最终交付的贡献 |
| **Where** | 在哪里做？ | 输入文件路径、输出文件路径 |
| **When** | 什么时候做？ | 步骤顺序、前置依赖 |
| **Who** | 谁来做？ | 主线程还是 subagent |
| **How** | 怎么做？ | 加载哪个 skill、用什么工具 |
| **How much** | 做到什么程度？ | 验收标准、质量要求 |

**5W2H 模板（写入 pipeline.json 的每个 step）：**
```json
{
  "id": "write_docx",
  "name": "DOCX正文写作",
  "5w2h": {
    "what": "根据大纲和需求拆解，撰写 DOCX 技术方案正文",
    "why": "这是投标交付的核心交付物，评标专家直接审阅",
    "where": "输入: artifacts/outline.md, artifacts/requirements.md; 输出: outputs/proposal.docx",
    "when": "在 outline 和 analyze 完成后执行",
    "who": "主线程 + subagent 并行写作不同章节",
    "how": "加载 bid-agent-docx-writing skill，使用 python-docx 操作 Word",
    "how_much": "覆盖所有评分点，正文样式符合模板，标题自动编号，题注正确"
  }
}
```

### 流程化

每个步骤必须标准化为可重复的流程：

**标准流程模板：**
```
1. 输入确认 → 检查前置产物是否存在且有效
2. 任务拆解 → 明确本步骤的子任务
3. 执行 → 调用 skill 或 subagent
4. 输出验证 → 检查产物是否符合预期
5. 状态更新 → 更新 pipeline.json
6. 清理 → 删除临时文件（如有）
```

### 标准化

建立可复用的标准：

**产物文件命名标准：**
- `artifacts/source-extract.md` — 源文档提取
- `artifacts/requirements.md` — 需求拆解
- `artifacts/scoring-points.md` — 评分点分析
- `artifacts/outline.md` — 大纲规划
- `outputs/proposal.docx` — 技术方案正文
- `outputs/demo-*.html` — HTML demo 页面

**步骤状态标准：**
- `pending` — 未开始
- `in_progress` — 进行中
- `done` — 已完成，产物已验证
- `blocked` — 被阻塞
- `skipped` — 跳过

**subagent 任务书标准：**
- 必须包含：任务边界、输入、输出要求、约束
- 必须返回：事实、证据、结论、风险

### 自动化

能自动化的步骤不要手动：

**自动化清单：**
| 步骤 | 自动化方式 |
|---|---|
| 源文档提取 | 用 Read 工具批量读取，写入 artifacts/ |
| 格式检查 | 运行 `check_bid_delivery.py` |
| 截图 | 运行 `capture-demo-screenshots.ps1` |
| 状态更新 | 每步完成后自动更新 pipeline.json |
| 红灯门检查 | 自动运行验证清单 |

**不能自动化的步骤：**
- 需求理解（需要人类判断）
- 大纲规划（需要全局视角）
- 最终验收（需要人类确认）

---

## Logic Verification Layer（逻辑校验层）

> 📖 详见 [principles/physical-validation.md](../../principles/physical-validation.md)

### 二元判断机制

每个关键决策点必须进行二元判断（需求理解、步骤规划、产物符合性、subagent 返回有效性、红灯门通过性），判断结果写入 `pipeline.json` 的 `decisions[]`：

```json
{
  "decisions": [
    {
      "timestamp": "2026-06-10T14:30:00",
      "point": "需求理解",
      "inference": "用户需要投标技术方案，不是独立文档",
      "evidence": ["历史对话", "招标文件存在", "AGENTS.md 工作场景"],
      "counter_evidence": [],
      "judgment": "OR",
      "confidence": "高"
    }
  ]
}
```

### 物理客观世界校验

每个推理结果必须通过四层物理客观校验（物理规则、数学规则、信息论规则、业务逻辑硬约束），校验记录写入 `pipeline.json` 的 `physical_checks[]`：

```json
{
  "physical_checks": [
    {
      "timestamp": "2026-06-10T14:30:00",
      "layer": "物理规则",
      "rule": "时间守恒",
      "formula": "Σ(步骤耗时) = 45分钟 ≤ 可用时间 120分钟",
      "result": "pass",
      "evidence": "extract(10min) + analyze(15min) + outline(10min) + write(10min) = 45min"
    }
  ]
}
```

**校验失败处理：**
- 第一/二/四层失败 → 记录到 `exceptions[]`，级别 L2，暂停 pipeline，向用户说明
- 第三层失败 → 记录到 `exceptions[]`，级别 L1，自动优化内容质量后重试

详细的四层校验规则、量化公式、反例和执行流程见 principles/physical-validation.md。

---

## Testing and Failure Handling（测试与失败处理）

### 测试驱动

每个步骤执行后必须进行测试验证：

**测试类型：**
| 类型 | 应用 |
|---|---|
| **存在性测试** | 产物文件是否存在？ |
| **完整性测试** | 产物内容是否完整？（非空、非截断） |
| **格式测试** | 产物格式是否正确？（DOCX 能打开、HTML 能渲染） |
| **质量测试** | 产物质量是否符合要求？（运行 check_bid_delivery.py） |
| **一致性测试** | 产物与其他产物是否一致？（功能点矩阵） |

**测试记录格式：**
```json
{
  "tests": [
    {
      "timestamp": "2026-06-10T15:00:00",
      "step_id": "write_docx",
      "test_type": "existence",
      "target": "outputs/proposal.docx",
      "result": "pass",
      "evidence": "文件存在，大小 2.3MB"
    }
  ]
}
```

### 失败处理增强

在原有 L1/L2/L3 基础上，增加**根因分析**：

**失败处理流程：**
```
检测到失败
  ↓
记录到 exceptions[]
  ↓
根因分析（5 Why）
  ↓
制定纠正措施
  ↓
执行纠正
  ↓
验证纠正效果
  ↓
更新 pipeline.json
```

**5 Why 根因分析示例：**
```
问题：DOCX 标题编号错误
Why 1: 为什么编号错误？ → 因为手动写入了编号文本
Why 2: 为什么手动写入？ → 因为不知道模板有自动编号
Why 3: 为什么不知道？ → 因为没有先分析模板
Why 4: 为什么没分析？ → 因为跳过了 template-analysis 步骤
Why 5: 为什么跳过？ → 因为 pipeline 规划时认为不需要

根因：pipeline 规划遗漏了模板分析步骤
纠正措施：回退到 extract 步骤，补充 template-analysis
```

---

## Skill Execution Standards（Skill 执行标准）

每个 skill 的执行也必须遵循上述原则：

### Skill 执行检查清单

**执行前：**
- [ ] 5W2H 是否明确？
- [ ] 输入产物是否有效？
- [ ] 是否有二元判断记录？
- [ ] 是否通过物理客观校验？

**执行中：**
- [ ] 是否按标准流程执行？
- [ ] 是否记录了关键决策？
- [ ] 是否监控了 subagent 返回质量？

**执行后：**
- [ ] 产物是否存在且完整？
- [ ] 是否通过了测试验证？
- [ ] 是否更新了 pipeline.json？
- [ ] 是否清理了临时文件？

### Skill 执行失败处理

skill 执行失败时，按以下优先级处理：
1. **重试** — 相同参数再试一次
2. **降级** — 用更简单的方法（如 subagent 失败则主线程接管）
3. **跳过** — 如果该步骤非关键，标记 skipped 并记录原因
4. **终止** — 如果该步骤关键且无法完成，终止 pipeline

---

## Core Concepts

### Pipeline Manifest
每个交付任务对应一个 `pipeline.json`，存放在交付物的工作目录下：

```
<work-dir>/
├── pipeline.json          # 流水线状态文件
├── artifacts/             # 中间产物目录
│   ├── source-extract.md  # 源文档提取结果
│   ├── requirements.md    # 需求拆解
│   ├── scoring-points.md  # 评分点分析
│   ├── outline.md         # 大纲/章节规划
│   └── review-notes.md    # 审查记录
└── outputs/               # 最终交付物
    ├── *.docx
    ├── *.html
    └── screenshots/
```

### pipeline.json 结构

```json
{
  "task": "任务简述",
  "created": "2026-06-10T14:00:00",
  "updated": "2026-06-10T15:30:00",
  "status": "in_progress",
  "source_files": [
    {"path": "招标文件路径", "type": "tender_doc", "extracted_to": "artifacts/source-extract.md"}
  ],
  "steps": [
    {
      "id": "extract",
      "name": "源文档提取",
      "status": "done",
      "input": ["source_files"],
      "output": ["artifacts/source-extract.md"],
      "summary": "提取了12个功能模块、38项技术要求、15个评分点"
    },
    {
      "id": "analyze",
      "name": "需求与评分点拆解",
      "status": "done",
      "input": ["artifacts/source-extract.md"],
      "output": ["artifacts/requirements.md", "artifacts/scoring-points.md"],
      "summary": "识别5大类需求，15个评分点中8个明确、7个需推断"
    },
    {
      "id": "outline",
      "name": "大纲规划",
      "status": "in_progress",
      "input": ["artifacts/requirements.md", "artifacts/scoring-points.md"],
      "output": ["artifacts/outline.md"],
      "summary": ""
    },
    {
      "id": "write_docx",
      "name": "DOCX正文写作",
      "status": "pending",
      "input": ["artifacts/outline.md", "artifacts/requirements.md"],
      "output": ["outputs/proposal.docx"],
      "summary": ""
    },
    {
      "id": "generate_diagrams",
      "name": "设计图/流程图生成",
      "status": "pending",
      "input": ["artifacts/outline.md"],
      "output": ["outputs/diagrams/"],
      "summary": ""
    },
    {
      "id": "quality_gate",
      "name": "红灯门验收",
      "status": "pending",
      "input": ["outputs/"],
      "output": ["artifacts/review-notes.md"],
      "summary": ""
    }
  ],
  "rules_discovered": [
    "流程图必须黑白/灰度",
    "题注必须用Caption样式按章节编号"
  ],
  "output_log": [],
  "loaded_skills": [],
  "decisions": [],
  "tests": [],
  "exceptions": []
}
```

### Step Status
- `pending` — 未开始
- `in_progress` — 进行中
- `done` — 已完成，产物已写入
- `blocked` — 被阻塞（注明原因）
- `skipped` — 跳过（注明原因）

---

## Operating Workflow

### Phase 1: 初始化流水线

收到多步骤交付任务时：

1. **确定工作目录** — 用户指定或根据项目结构推断
2. **创建 pipeline.json** — 填入任务描述、源文件列表、初始步骤规划
3. **创建 artifacts/ 和 outputs/ 目录**

步骤规划模板（按任务类型调整）：

| 步骤 ID | 名称 | 典型产物 |
|---|---|---|
| `extract` | 源文档提取 | `source-extract.md` |
| `semantic_decompose` | 语义分解与关系分析 | `requirements.md`, `relationship-map.md`, `analysis-summary.md` |
| `analyze` | 需求/评分点拆解 | `requirements.md`, `scoring-points.md` |
| `process_excel` | Excel/CSV 表格处理 | `requirements-matrix.md`, `scoring-points.md`, `compliance-response.md` |
| `outline` | 大纲/章节规划 | `outline.md` |
| `write_docx` | DOCX 正文写作 | `*.docx` |
| `generate_diagrams` | 设计图生成 | `diagrams/*.png` |
| `build_html` | HTML demo 构建 | `*.html`, `style.css` |
| `capture_screenshots` | 截图验收 | `screenshots/*.png` |
| `quality_gate` | 红灯门验收 | `review-notes.md` |

### Phase 2: 源文档提取（关键步骤）

这是解决"每次重新读取"问题的核心。

**规则：每份源文档只读取一次，提取结果写入 `artifacts/` 下的结构化文件。**

提取类型和对应产物：

| 源文档类型 | 提取产物 | 提取内容 |
|---|---|---|
| 招标文件 | `source-extract.md` | 项目概况、功能模块列表、技术要求、商务要求、评分标准、格式要求、交付要求 |
| 格式模板 | `template-analysis.md` | 样式名称、标题层级规则、编号规则、正文字号字体、页眉页脚 |
| 需求清单 | `requirements.md` | 功能需求分类、优先级、验收条件 |
| 既有交付物 | `existing-review.md` | 已有章节结构、质量问题、可复用内容 |

提取产物文件格式：

```markdown
# 源文档提取：[文件名]

## 提取时间
2026-06-10 14:00

## 文件信息
- 路径：xxx
- 类型：招标文件 / 模板 / 需求清单
- 页数/字数：约 xx 页 / xx 字

## 关键内容

### 项目概况
[提取的项目基本信息]

### 功能模块清单
| 编号 | 模块名称 | 子功能数 | 关键要求 |
|---|---|---|---|
| 1 | xxx | 5 | xxx |

### 技术要求
[逐条提取的技术要求]

### 评分标准
| 评分项 | 分值 | 评分要点 | 响应策略 |
|---|---|---|---|
| xxx | 10 | xxx | xxx |

### 格式要求
[字体、字号、标题层级、编号规则、图表要求等]

### 交付要求
[交付物清单、格式、数量、截止时间]

## 待确认事项
- [需要向用户确认的不明确点]
```

### Phase 3: 执行后续步骤

每个步骤执行前：

1. **读取 pipeline.json** — 确认当前步骤和前置步骤状态
2. **读取前置步骤的产物文件** — 而不是重新读取源文档
3. **执行步骤任务**
4. **写入产物文件**
5. **更新 pipeline.json** — 标记步骤状态、填写 summary

### Phase 4: 跨会话恢复

新会话继续之前的任务时：

1. **定位 pipeline.json** — 在工作目录或用户指定路径
2. **读取当前状态** — 哪些步骤 done、哪个 in_progress、哪些 pending
3. **读取已完成步骤的产物** — 直接获取上下文，不重新提取
4. **从 in_progress 或第一个 pending 步骤继续**

### Phase 5: 收尾

所有步骤完成后：

1. 更新 pipeline.json 的 status 为 `done`
2. 把本次发现的新规则沉淀到 `rules_discovered`
3. 如果有通用规则，同步更新到任务文件夹的 `knowledge/skill-integration-package.md` 或对应 skill 的 SKILL.md

---

## Integration with Existing Skills

pipeline skill 不替代现有 skill，而是在它们之上提供编排层：

```
用户任务
  ↓
bid-delivery-quality-gate（总入口：需求理解 + 交付物判断 + 质量审查 + 最终验收）
  ↓（复杂多步骤任务）
delivery-pipeline（规划 + 状态 + 产物管理）
  ├── bid-semantic-decomposer（语义分析与需求拆解）
  ├── bid-excel-workflow（Excel 表格与矩阵处理）
  ├── bid-agent-docx-writing（DOCX 写作）
  ├── gov-demo-html-workflow（HTML demo）
  ├── agent-project-delivery（具体功能项目）
  └── ui-ux-pro-max（UI/UX 增强）
  ↓（验收）
bid-delivery-quality-gate（红灯门 + 验收）
```

调用关系：
- `bid-delivery-quality-gate` 是总入口，所有任务从这里开始
- 对于简单单步骤任务，quality-gate 直接分派到专项 skill
- 对于复杂多步骤任务，quality-gate 调用 delivery-pipeline 进行规划，然后 delivery-pipeline 分派到专项 skill
- delivery-pipeline 的每个步骤执行时，加载对应的专项 skill
- 最终验收回到 quality-gate，执行红灯门检查

---

## Step-Level Dispatch

| 步骤 | 加载的 Skill |
|---|---|
| `extract` | 无（直接用 Read 工具提取） |
| `semantic_decompose` | `bid-semantic-decomposer` |
| `analyze` | 无（结构化分析，写入 artifacts） |
| `process_excel` | `bid-excel-workflow` |
| `outline` | 无（基于 artifacts 规划大纲） |
| `write_docx` | `bid-agent-docx-writing` |
| `generate_diagrams` | `bid-agent-docx-writing`（Diagram Gates） |
| `build_html` | `gov-demo-html-workflow` + `ui-ux-pro-max` |
| `agent_project` | `agent-project-delivery` |
| `capture_screenshots` | `gov-demo-html-workflow`（截图脚本） |
| `quality_gate` | `bid-delivery-quality-gate`（Red-Flag Stop Gate） |

---

## Subagent Orchestration

pipeline 的核心价值之一是**把步骤编排和 subagent 调度打通**。主线程负责规划和整合，subagent 负责独立 bounded 的执行。

### 调度原则（继承 AGENTS.md）
- 使用 subagent 前先拆清任务边界；每个 subagent 只负责一个明确问题
- 每个 subagent 必须返回：事实、证据、结论、风险
- 主线程必须汇总 subagent 结果，去重、交叉验证冲突点，给出最终判断
- subagent 的任务书、推理过程不得进入最终交付正文
- 控制成本：简单步骤不要启用 subagent；不做递归式多层派发

### 步骤与 subagent 映射

| 步骤 | 是否适合 subagent | 调度模式 | 说明 |
|---|---|---|---|
| `extract` | 可选 | 并行 | 多份源文档可并行提取，每份文档一个 subagent |
| `analyze` | 推荐 | 并行 | 需求拆解、评分点分析、格式要求分析可并行 |
| `process_excel` | 推荐 | 并行 | 多个工作表、评分表、响应表可分给不同 subagent，但主线程必须统一字段和行数校验 |
| `outline` | 不推荐 | 主线程 | 大纲需要全局视角，主线程基于 artifacts 规划 |
| `write_docx` | 推荐 | 并行 | 不同章节可分配给不同 subagent 并行写作 |
| `generate_diagrams` | 推荐 | 并行 | 每张图独立，一个 subagent 一张图 |
| `build_html` | 推荐 | 并行 | 不同页面可分配给不同 subagent |
| `agent_project` | 推荐 | 并行 | 不同智能体/叶子节点可并行 |
| `capture_screenshots` | 不推荐 | 主线程 | 截图脚本需要顺序执行 |
| `quality_gate` | 推荐 | 并行 | 符合性审查、格式审查、一致性审查可并行 |

### Subagent 任务书模板

每个 subagent 的任务书必须包含以下结构：

```
## 任务边界
- 你负责：[明确的 bounded 任务]
- 你不负责：[排除项]
- 所属 pipeline 步骤：[step id]

## 输入
- 读取文件：[artifacts/ 下的具体文件路径]
- 参考 skill：[需要加载的 SKILL.md 路径]

## 输出要求
- 写入文件：[具体输出路径]
- 返回格式：
  1. 事实：你做了什么，产出了什么文件
  2. 证据：验证命令和结果
  3. 结论：任务是否完成
  4. 风险：发现的问题或不确定点

## 约束
- [从 pipeline.json 的 rules_discovered 提取的相关规则]
- [从对应专项 skill 提取的关键 gate 规则]
```

### 并行调度模式

当多个步骤或子任务可以并行时，主线程按以下模式调度：

```
主线程：规划 pipeline.json，拆分子任务
  ├── subagent-A：步骤 X 的子任务 1（输入 → 输出）
  ├── subagent-B：步骤 X 的子任务 2（输入 → 输出）
  └── subagent-C：步骤 X 的子任务 3（输入 → 输出）
主线程：收集所有 subagent 返回
  ├── 去重、交叉验证冲突点
  ├── 更新 pipeline.json（步骤状态、summary）
  └── 决定下一步
```

### 典型并行场景

**场景 1：多份源文档并行提取**
```
主线程：创建 pipeline.json，列出 3 份源文件
  ├── subagent-1：提取招标文件 → artifacts/tender-extract.md
  ├── subagent-2：提取格式模板 → artifacts/template-analysis.md
  └── subagent-3：提取既有交付物 → artifacts/existing-review.md
主线程：汇总提取结果，更新 pipeline.json
```

**场景 2：多章节并行写作**
```
主线程：基于 outline.md 拆分章节任务
  ├── subagent-A：第1-3章写作（加载 bid-agent-docx-writing）
  ├── subagent-B：第4-6章写作（加载 bid-agent-docx-writing）
  └── subagent-C：第7-9章写作（加载 bid-agent-docx-writing）
主线程：整合章节，检查一致性，更新 pipeline.json
```

**场景 3：HTML demo 多页面并行构建**
```
主线程：基于 outline 拆分页面任务，分发 style.css 和侧边栏结构
  ├── subagent-A：页面 1-3（加载 gov-demo-html-workflow）
  ├── subagent-B：页面 4-6（加载 gov-demo-html-workflow）
  └── subagent-C：页面 7-9（加载 gov-demo-html-workflow）
主线程：检查侧边栏一致性、链接完整性、风格统一，更新 pipeline.json
```

**场景 4：红灯门并行审查**
```
主线程：触发 quality_gate 步骤
  ├── subagent-A：符合性审查（需求覆盖、评分点响应）
  ├── subagent-B：格式审查（DOCX 样式、题注、编号）
  ├── subagent-C：一致性审查（功能点矩阵、图文对应）
  └── subagent-D：运行 check_bid_delivery.py
主线程：汇总审查结果，判定红灯/绿灯，决定修复优先级
```

### 主线程整合规则

subagent 返回后，主线程必须：

1. **收集** — 读取每个 subagent 的事实、证据、结论、风险
2. **去重** — 多个 subagent 报告同一问题时合并
3. **交叉验证** — subagent 结论冲突时，回到 artifacts/ 中的源数据验证
4. **最终判断** — 主线程给出最终结论，不直接转述 subagent 原文
5. **更新 pipeline.json** — 写入步骤状态、summary、发现的问题
6. **沉淀规则** — 新发现的通用规则写入 `rules_discovered`

### pipeline.json 中的 subagent 记录

每个步骤的 pipeline.json 条目可扩展记录 subagent 使用情况：

```json
{
  "id": "write_docx",
  "name": "DOCX正文写作",
  "status": "done",
  "input": ["artifacts/outline.md", "artifacts/requirements.md"],
  "output": ["outputs/chapter-1.docx", "outputs/chapter-2.docx"],
  "summary": "3章并行写作完成，主线程整合一致性检查通过",
  "subagents": [
    {"task": "第1章写作", "status": "done", "output": "outputs/chapter-1.docx"},
    {"task": "第2章写作", "status": "done", "output": "outputs/chapter-2.docx"},
    {"task": "第3章写作", "status": "done", "output": "outputs/chapter-3.docx"}
  ]
}
```

---

## Artifact Reuse Rules

1. **源文档提取产物** — 同一份源文档在同一 pipeline 内只提取一次；如果新 pipeline 引用同一源文件且内容未变，可直接复用旧产物
2. **分析产物** — `requirements.md`、`scoring-points.md` 可跨 pipeline 复用，但需检查版本是否匹配当前招标文件
3. **大纲产物** — 通常不跨 pipeline 复用，因为每次交付的章节结构可能不同
4. **规则记录** — `rules_discovered` 中的通用规则应沉淀到 skill pack 级别

---

## Prompt Template

```
使用 delivery-pipeline skill 规划本次交付。

任务目标：[描述交付目标]
源文件：[列出招标文件、模板等路径]
输出目录：[指定工作目录]

要求：
1. 创建 pipeline.json 和 artifacts/ 目录
2. 先提取源文档关键内容到 artifacts/，后续步骤不再重复读取源文件
3. 按步骤执行，每步更新 pipeline.json
4. 最终通过红灯门验收
```

---

## Red-Flag Gate

以下情况必须停止修正：

- 某个步骤需要读取已在 artifacts/ 中有提取产物的源文档 → 必须使用产物，不重新读取
- pipeline.json 存在但步骤状态与实际产物不一致 → 必须对齐后再继续
- 跨会话恢复时跳过 pipeline.json 直接从头开始 → 必须先读取 pipeline.json
- 步骤产物文件缺失但标记为 done → 必须回退状态并补做

---

## Exception Handling（黑天鹅处理）

### 异常分类

| 级别 | 类型 | 示例 | 处理策略 |
|---|---|---|---|
| L1 可恢复 | 步骤执行失败 | subagent 超时、文件写入失败、格式解析错误 | 重试或降级，记录到 `exceptions[]` |
| L2 需确认 | 需求变更/歧义 | 用户中途改需求、源文档版本不对、产物不符合预期 | 暂停 pipeline，向用户确认，更新步骤规划 |
| L3 不可恢复 | 基础资源损坏 | pipeline.json 损坏、源文档无法读取、artifacts/ 被删除 | 终止 pipeline，报告损失，建议从备份恢复 |

### 异常捕捉机制

**每个步骤执行前后必须检查：**

1. **执行前检查**
   - 前置步骤状态是否为 `done`
   - 前置产物文件是否存在且可读
   - 产物文件大小/格式是否合理（非空、非损坏）

2. **执行中监控**
   - subagent 是否返回了有效结果（事实/证据/结论/风险四要素）
   - 产物文件是否成功写入
   - 是否出现未预料的错误信息

3. **执行后验证**
   - 产物文件是否存在
   - 产物内容是否符合预期（非空、非乱码、结构正确）
   - 更新 pipeline.json 状态

### 异常记录格式

pipeline.json 新增 `exceptions[]` 字段：

```json
{
  "task": "...",
  "steps": [...],
  "exceptions": [
    {
      "timestamp": "2026-06-10T15:30:00",
      "step_id": "write_docx",
      "level": "L1",
      "type": "subagent_timeout",
      "message": "subagent-A 执行超时，未返回结果",
      "action_taken": "retry",
      "resolved": true,
      "resolution": "重试后成功完成"
    },
    {
      "timestamp": "2026-06-10T16:00:00",
      "step_id": "build_html",
      "level": "L2",
      "type": "requirement_change",
      "message": "用户要求增加审批流程页面",
      "action_taken": "pause_and_confirm",
      "resolved": false,
      "resolution": "待用户确认新增页面范围"
    }
  ]
}
```

### 处理流程

**L1 可恢复异常：**
```
检测到异常 → 记录到 exceptions[] → 根据异常类型判断是否重试（如果异常原因不会因重试而改变则不重试，如果是暂时性问题可重试）
  ├── 重试成功 → 标记 resolved=true，继续执行
  └── 重试失败 → 尝试降级方案
        ├── 降级成功 → 记录降级方案，继续执行
        └── 降级失败 → 标记步骤 blocked，向用户报告
```

**L2 需确认异常：**
```
检测到异常 → 记录到 exceptions[] → 暂停 pipeline
  → 向用户说明情况 → 等待用户决策
  ├── 用户确认继续 → 更新步骤规划，恢复执行
  ├── 用户要求修改 → 调整 pipeline.json，重新规划受影响步骤
  └── 用户要求终止 → 标记 pipeline status=terminated，保存当前状态
```

**L3 不可恢复异常：**
```
检测到异常 → 记录到 exceptions[] → 立即终止 pipeline
  → 标记 status=failed → 报告损失清单
  → 建议恢复方案（从备份恢复/重新创建 pipeline）
```

### 常见黑天鹅场景与应对

| 场景 | 检测方式 | 应对方案 |
|---|---|---|
| subagent 返回空结果或乱码 | 检查返回内容是否包含四要素 | L1：重试；仍失败则主线程接管 |
| 产物文件写入后消失 | 执行后立即检查文件存在性 | L1：重新写入；仍失败则 L3 |
| 源文档格式异常（如 DOCX 损坏） | 读取时捕获异常 | L2：询问用户是否有备份或替代文件 |
| pipeline.json 被意外修改/损坏 | 读取时校验 JSON 格式 | L3：从备份恢复或重建 pipeline |
| 用户需求根本性变化 | 用户明确说明或产物严重不符预期 | L2：暂停，重新规划步骤，可能重建 pipeline |
| 步骤间级联失败 | 执行前检查前置产物有效性 | L1：回退前置步骤状态，重新执行 |
| 未知交付物类型 | quality-gate dispatch 无法匹配 | L2：向用户确认交付物类型和验收标准 |

### 防御性编程原则

1. **不信任前置步骤** — 即使前置步骤标记为 `done`，也要验证产物文件存在且可读
2. **不信任 subagent 返回** — 检查返回内容是否包含事实/证据/结论/风险四要素
3. **不信任文件写入** — 写入后立即检查文件是否存在
4. **不信任用户记忆** — 跨会话恢复时必须读取 pipeline.json，不依赖用户口述进度
5. **不信任模型判断** — 关键决策（如需求变更）必须向用户确认，不自行决定

### 异常升级路径

```
步骤执行异常
  ↓
L1 可恢复？ ──是──→ 重试/降级 → 成功？ ──是──→ 继续执行
  │                              │
  否                             否
  ↓                              ↓
L2 需确认？ ──是──→ 暂停，向用户确认 → 用户决策 → 恢复/调整/终止
  │
  否
  ↓
L3 不可恢复 → 终止 pipeline，报告损失
```

---

## Anti-Repetition Mechanism（防重复机制）

### 问题本质

模型在"理解需求→调用工具→生成内容"流程中，因状态记忆缺失或逻辑判断偏差，导致同一环节被反复触发。表现为：
- 重复输出相同的思维链（Thought）
- 重复加载同一份 skill 文档
- 重复执行已完成的步骤
- 重复生成相同内容

### 根因分类

| 根因 | 表现 | 解决机制 |
|---|---|---|
| 思维链无去重 | 每次生成前重复相同的思考逻辑 | 输出哈希去重 + 单轮单次约束 |
| Skill 调用无缓存 | 重复读取同一份 SKILL.md | 已读标记 + 执行进度参数 |
| 上下文窗口溢出 | 丢失"已输出过"的记忆 | 上下文摘要 + 重复检测 |
| 提示词边界模糊 | 模型不确定该输出几次 | 强制单轮单次约束 |

### 机制一：思维链去重（Thought Deduplication）

**规则：同一轮对话中，相同思考逻辑只输出一次。**

```
每次输出 Thought 前：
  1. 计算当前 Thought 的内容哈希（前 50 字）
  2. 检查 output_log[] 中是否已有相同哈希
  3. 若已存在 → 跳过该 Thought，直接进入执行/输出环节
  4. 若不存在 → 输出 Thought，并记录到 output_log[]
```

**output_log 结构（记录在 pipeline.json 中）：**
```json
{
  "output_log": [
    {
      "timestamp": "2026-06-10T14:30:00",
      "type": "thought",
      "hash_prefix": "a3f2c1...",
      "content_summary": "分析用户需求：高信息密度原型",
      "step": "analyze"
    },
    {
      "timestamp": "2026-06-10T14:31:00",
      "type": "skill_load",
      "hash_prefix": "b7e4d9...",
      "content_summary": "加载 agent-project-delivery SKILL.md",
      "step": "extract"
    }
  ]
}
```

### 机制二：Skill 调用缓存（Skill Call Caching）

**规则：同一份 skill 文档在同一 pipeline 执行周期内只加载一次。**

```
每次加载 skill 前：
  1. 检查 loaded_skills[] 中是否已包含该 skill 路径
  2. 若已加载 → 直接使用内存中的内容，不重新读取文件
  3. 若未加载 → 读取文件，记录到 loaded_skills[]，提取关键规则
```

**loaded_skills 结构：**
```json
{
  "loaded_skills": [
    {
      "path": "skills/agent-project-delivery/SKILL.md",
      "loaded_at": "2026-06-10T14:30:00",
      "key_rules_extracted": ["侧边栏结构", "信息密度标准", "CSS类名清单"],
      "status": "active"
    }
  ]
}
```

**执行进度参数：**
每次调用 skill 时携带当前 pipeline 状态，避免 skill 内部重新做已完成的工作：
```
调用 skill 时传入：
- pipeline_status: { current_step: "write", completed_steps: ["extract", "analyze", "outline"] }
- artifacts_available: ["scoring-points.md", "outline.md"]
- skip_steps: ["extract"]  ← 已完成的步骤不再执行
```

### 机制三：上下文摘要（Context Summarization）

**规则：当对话历史过长时，定期生成摘要，防止模型丢失"已做过什么"的记忆。**

```
触发条件（满足任一即触发）：
- 当上下文长度开始影响推理质量时（表现为遗漏前文信息、重复已做判断）
- 当上下文接近模型窗口上限时（工程默认值，可根据模型能力调整）
- 检测到重复输出模式（连续输出内容出现无进展的重复）

摘要内容：
1. 已完成步骤清单（从 pipeline.json 读取）
2. 已加载 skill 清单（从 loaded_skills 读取）
3. 已输出 Thought 摘要（从 output_log 读取）
4. 当前待执行步骤
5. 关键决策记录（从 decisions 读取）
```

**摘要写入位置：** 作为 system prompt 补充注入，不写入 pipeline.json。

### 机制四：单轮单次约束（Single-Pass Constraint）

**规则：每个步骤在每个执行周期内只执行一次，不重复。**

```
步骤执行前检查：
  1. 读取 pipeline.json 中该步骤的 status
  2. 若 status = "done" → 跳过，不重新执行
  3. 若 status = "in_progress" → 检查是否有未解决的异常
     - 有异常 → 按异常处理流程处理
     - 无异常 → 继续执行（可能是上次中断）
  4. 若 status = "pending" → 正常执行

禁止行为：
- 禁止对 status="done" 的步骤重新执行（除非用户明确要求重做）
- 禁止在同一轮对话中对同一文件重复写入相同内容
- 禁止对同一需求重复进行根逻辑推断（推断结果已记录在 decisions[] 中）
```

### 机制五：重复检测与自动中断（Repetition Detection）

**规则：检测到重复模式时自动中断，防止无限循环。**

```
检测指标：
1. 内容重复：连续输出内容出现无进展的重复
2. 步骤重复：同一步骤被无进展地重复执行
3. Skill 重复：同一 skill 被无必要地重复加载
4. Thought 重复：相同思考逻辑被无进展地重复

检测到重复时：
  1. 立即中断当前操作
  2. 记录到 exceptions[]（级别 L1，类型 repetition_detected）
  3. 读取 pipeline.json 确认当前状态
  4. 跳过重复环节，直接进入下一环节
  5. 向用户简要说明："检测到重复执行 [X]，已跳过，继续执行 [Y]"
```

### 防重复检查清单

每个步骤执行前必须通过以下检查：

- [ ] 该步骤 status 是否为 done？→ 是则跳过
- [ ] 该 skill 是否已加载？→ 是则使用缓存
- [ ] 该 Thought 是否已输出？→ 是则跳过
- [ ] 该文件是否已写入相同内容？→ 是则跳过
- [ ] 过去 3 轮是否执行过相同操作？→ 是则中断并跳转

### 防重复机制与异常处理的联动

```
重复检测触发
  ↓
记录到 exceptions[]（type: repetition_detected）
  ↓
检查 pipeline.json 当前状态
  ↓
跳过重复环节 → 进入下一环节
  ↓
若无法确定下一环节 → L2 暂停，向用户确认
```
