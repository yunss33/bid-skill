---
name: bid-delivery-quality-gate
description: Use when producing or reviewing bid/proposal deliverables that combine DOCX writing, Excel/spreadsheet processing, government-facing HTML demos, diagrams, screenshots, captions, and long-context requirement materials. Triggers include tender documents, proposal sections, scoring tables, requirement matrices, Excel workbooks, government software demos, design diagrams, figure captions, Word formatting, screenshot delivery, quality gates, red-flag review, or consolidating multiple project skills into one reusable workflow.
---

# Bid Delivery Quality Gate

## Purpose

Use this skill as the main entry point for投标交付工作 that mixes writing, Excel/spreadsheet processing, DOCX formatting, diagrams, HTML demos, screenshots, and review. Its job is to prevent the recurring failures seen in this project: reader-facing content leaking internal prompts, spreadsheet traceability loss, DOCX style drift, inconsistent function descriptions, wrong diagram style, poor screenshot layout, weak verification, and long-context information loss.

The final deliverable must read as a professional bid response for招标审核人员、评标专家、采购方业务人员和技术人员. It must not expose AI prompts, author notes, generation process, subagent tasks, implementation chatter, or file-context phrases such as “根据 A 文档”.

---

## Mandatory Questioning Gate (强制反问闸门)

> **本闸门为强制执行项，非可选项。** 收到任何投标交付任务后，主智能体必须**先反问、再选 skill、再行动**。违反本闸门将直接导致主智能体跑偏返工，已在 `docs/toyota-waste-analysis.md` 案例 2026-06-12-001 中复盘。

### 必填 5 问（缺一不可）

收到投标交付任务后，必须依次询问用户以下 5 个问题（或通过 `AskUserQuestion` 工具结构化反问），并把答复记录到 `pipeline.json` 的 `decisions[]`：

| # | 必问问题 | 反问目的 | 不问的典型后果 |
|---|---|---|---|
| Q1 | **最终读者是谁？**（评标专家 / 采购方业务人员 / 内部技术团队 / 工程团队） | 决定正文语域、术语深度、是否需要展开图 | 把面向工程团队的拓扑图交给评标专家，术语过深 |
| Q2 | **交付物类型是什么？**（DOCX 标书章节 / HTML demo / 设计图流程图 / 截图 / 组合包） | 决定走 DOCX/HTML/图/截图哪条专项 skill | 把图当正文、把 HTML 当 DOCX |
| Q3 | **分析视角是什么？**（语义拓扑 / 句法主谓宾 / 数学逻辑必要充分合取析取 / 业务流时序 / 状态机 / 业务实体关系） | 决定走 `bid-semantic-decomposer` 还是 `bid-agent-feature-decomposer` 还是其他 | **核心跑偏点**：用户说"拆分/分析"时不问视角，套层级结构图 |
| Q4 | **覆盖范围是什么？**（全部 8 能力层 / 单个能力层样板 / 单个能力层全集） | 决定全量还是样板先行 | 一次做完全部后用户说"方向不对"，整批返工 |
| Q5 | **交付物集成位置？**（独立 .md 源码 / 嵌入现有 HTML / 新增索引页） | 决定文件结构和交付链路 | 文件散落无法统一评审 |

### 反问时机与判定

```
用户输入投标交付任务
  ↓
【闸门 1】必填 5 问 → 必须得到答复（或用户明示"你看着办"）
  ↓
【闸门 2】基于答复查整合包 [docs/skill-integration-package.md] 路由表
  ↓
【闸门 3】读候选 skill 的 frontmatter description，确认触发词命中
  ↓
【闸门 4】若仍有歧义，再反问 1-2 题（不超 3 题）
  ↓
进入 skill 执行
```

### 反问豁免（无需反问即可行动）

仅限以下场景，且必须在 `decisions[]` 中写明豁免原因：

- 用户已在前置对话中明确答复 5 问中至少 3 问
- 用户明确说"你看着办"或"按默认流程"
- 用户直接调用具体 skill 名（如"用 bid-semantic-decomposer"）

### 反问错误的复盘

参见 `docs/toyota-waste-analysis.md` 案例 2026-06-12-001：
- 用户说"我需要拆分原子节点，并生成html页面" → 主智能体没问 Q3（分析视角）→ 套用 `agent-project-delivery` 层级结构图 → 跑偏 → 返工 2 轮

---

## Core Principles

本 skill 通过 `delivery-pipeline` 间接应用以下核心原则（详见 [principles/](../../principles/)）：

- [内容边界原则](../../principles/content-boundary.md) — 四类内容切分（任务指令/参考资料/内部记录/正文），防止指令混入成品
- [读者视角交付闸门](../../principles/reader-perspective.md) — 确认最终读者，防止作者视角内容泄露
- [反问机制](../../principles/questioning-mechanism.md) — 需求模糊时强制反问，防止自行猜测
- [物理客观校验](../../principles/physical-validation.md) — 四层校验（物理/数学/信息论/业务逻辑），防止逻辑成立但现实不可能的结论

## When to Use

- 收到招标文件、评标要求、采购需求等投标相关材料时
- 需要生成 DOCX 标书章节、Excel/CSV 表格分析、HTML demo、设计图、流程图等交付物时
- 需要进行质量审查、红线检查、读者视角验证时
- 需要整合多个专项 skill（Excel/DOCX/HTML/设计图）完成综合交付任务时
- 复杂投标交付任务应先使用本 skill 作为总入口，再分派到专项 skill

## Dispatch Rules

**调用关系说明**：
- `bid-delivery-quality-gate` 是**总入口**，负责需求理解、交付物类型判断、质量审查和最终验收
- `delivery-pipeline` 是**多步骤任务规划工具**，负责步骤拆解、中间产物持久化、进度追踪、跨会话恢复
- 专项 skill（Excel/DOCX/HTML/具体功能项目）负责具体交付物生成

**分派规则**：
- 对于简单单步骤任务（如"写一个 DOCX 章节"、"生成一个 HTML 页面"），直接从本 skill 分派到专项 skill
- 对于复杂多步骤任务（如"根据招标文件生成完整投标包"），先使用 [delivery-pipeline](../delivery-pipeline/SKILL.md) 创建 pipeline 计划，再分派到专项 skill
- 对于文本撰写、文本修改、质量增强、减少同质化、提示词/工作稿转正式正文，先使用 [bid-writing-logic-enhancer](../bid-writing-logic-enhancer/SKILL.md) 建立业务逻辑和正式正文边界，再进入 DOCX/HTML/图文专项 skill
- 对于招标文件的语义理解、需求实体抽取、评分点映射、依赖关系分析和结构化分解，使用 [bid-semantic-decomposer](../bid-semantic-decomposer/SKILL.md) 完成语义分析后（产出 topology-tree + logic-points + 知识图谱），再进入后续的 analyze 和 writing 阶段
- 对于标书原文扩展、智能体功能点逐层拆解、需求理解→设计方案→功能实现的系统化展开，使用 [bid-agent-feature-decomposer](../bid-agent-feature-decomposer/SKILL.md) 完成三层逻辑扩展后，再按需交接给 DOCX/HTML/图文专项 skill。**可接收 bid-semantic-decomposer 的拓扑树和逻辑点清单作为增强输入**
- 对于从标书原文抽出功能点清单、生成原文/功能点对照 HTML、并把功能实现正文写入 DOCX 的子任务，使用 [智能体功能点拆分](../智能体功能点拆分/SKILL.md)；它是 `bid-agent-feature-decomposer` 的特定子任务工具，需要先生成对照表时优先调用
- 对于 Excel/XLSX/CSV 表格、评分表、需求矩阵、符合性/偏离表、商务响应表、技术响应表、报价表和 DOCX-ready 表格准备，使用 [bid-excel-workflow](../bid-excel-workflow/SKILL.md)
- 对于 DOCX 标书写作、标题层级、正文样式、题注、图片绑定、灰度图、Word 包检查，使用 [bid-agent-docx-writing](../bid-agent-docx-writing/SKILL.md)
- 对于 DOCX 功能点配图、红框重点、主页面+详情页拆图、Caption 题注、图文相邻、自动校验报告，使用 [bid-docx-feature-figure-workflow](../bid-docx-feature-figure-workflow/SKILL.md)
- 对于政务 HTML demo、多页工作流、截图采集、蓝白政务软件 UI，使用 [gov-demo-html-workflow](../gov-demo-html-workflow/SKILL.md)
- 对于具体功能项目交付（功能层级分解、叶子节点原型页、非叶子节点 Mermaid 图、侧边栏导航、独立项目文件夹），使用 [agent-project-delivery](../agent-project-delivery/SKILL.md)
- 对于 HTML 演示文稿、PPT 风格页面、幻灯片、演讲者模式页面、小红书图文等静态 HTML 展示物的生成，使用 [html-ppt](../html-ppt/SKILL.md) 按模板驱动方式生成，包含 36 主题/31 布局/27 动画/演讲者模式
- 对于直接代码/脚本修改，遵循项目编码工作流并用真实命令验证
- 对于完整任务启动提示词，使用 [prompts/master-prompt.md](../../prompts/master-prompt.md)
- 对于前向测试本包，使用 [tests/forward-test-cases.md](../../tests/forward-test-cases.md)
- 对于轻量红线检查，运行 [scripts/check_bid_delivery.py](../../scripts/check_bid_delivery.py)

不要盲目拆分责任。主线程拥有最终集成权，必须协调写作质量、DOCX 格式、图表输出、HTML 截图和用户约束之间的冲突。

## Operating Workflow
1. Clarify the deliverable type: DOCX正文、图/设计图、HTML demo、截图、需求清单、脚本, or a combined package.
2. Locate source materials before writing:招标文件、格式模板、既有稿、需求清单、HTML 页面、脚本、图片目录、输出文件.
3. For writing or revision tasks, run the writing logic pass before drafting:
   - classify input into task instruction / reference material / internal record / final-body candidate
   - build the capability chain: 业务场景 → 输入材料 → 处理动作 → 规则/校验 → 可见输出 → 流程衔接 → 质量结果
   - convert prompt/review labels into formal bid prose
   - remove “最小处理节点 / 输出与验收口径 / 交付成果与验收口径 / 验收时 / 以下按 / 拆分 / 原子能力 / 原子节点” from formal body
4. Build a small working context record for long tasks:
   - source files used
   - target output files
   - task workspace path and material/output indexes
   - MD draft path, DOCX/Word output path, conversion command, template path, and style/caption checks when Markdown is converted into a formal document
   - accepted naming/numbering rules
   - unresolved assumptions
   - verification commands and results
   Use `scripts/create_bid_workspace.py` from this skill pack when a task needs a standard folder structure. The default workspace layout is `00_source/`, `01_analysis/`, `02_drafts/`, `03_html_demo/`, `04_docx/`, `05_review/`, and `index.md`. Keep this record internal; do not copy task indexes, script logs, or conversion notes into formal bid body text.
5. If the task is broad, use subagents for independent bounded checks such as需求拆解、评分点审查、图文一致性、DOCX 格式风险、HTML 视觉风险. Each subagent must return facts, evidence, conclusion, and risk. The main thread must verify and integrate; subagent output is never copied directly into the final deliverable.
6. Implement the smallest coherent change that improves the deliverable without breaking existing structure.
7. Run the red-flag gates below before final response.

For script or code work, use a simple delivery loop: plan the smallest testable change, implement it, run a command that proves the result, read the output, then report only what the evidence supports.

## Evidence Rule
Do not claim a deliverable is complete, fixed, clean, valid, or ready without fresh verification evidence from this turn.

Before any completion claim:

1. Identify the command or inspection that proves the claim.
2. Run the full check, or clearly state why it cannot be run.
3. Read the result, including exit code or observed artifact.
4. State the actual result with evidence.
5. Report unchecked parts as risk, not as success.

Do not rely on “should work”, prior runs, subagent success reports, partial checks, or visual assumptions.

## Reader-Facing Boundary
Treat these as internal-only and never include them in formal deliverables unless the user explicitly asks for an internal document:

- prompt text, system rules, model instructions, chain-of-work notes
- subagent assignment, review checklist, tool logs, script planning
- “本文将/本章将/本节课/怎么讲/学习重点/使用方式” meta-narration
- “根据 A 文档/根据上下文/依据用户给出的提示词” context leakage
- author notes, recording plans, frontend implementation notes, design process notes
- review-draft labels: “最小处理节点”“输出与验收口径”“交付成果与验收口径”“验收时”“以下按功能点拆分”“原子能力”“原子节点”

Convert source context into reader-facing expressions:

- Bad: “根据 A 文档，本功能需要支持公报公告生成。”
- Good: “系统面向公报公告编制场景，支持材料接收、要点抽取、正文生成、格式校验和发布前复核。”
- Bad: “最小处理节点：知识库调用。输出与验收口径：输出知识候选……”
- Good: “系统围绕知识库调用建立检索、适配、补充和来源记录环节，形成知识候选、适配结果、补充素材和来源记录，质量核查重点包括补充内容与页面主题的一致性以及是否存在无依据扩写。”

If word count is short, add substantive bid content only:需求理解、响应条款、功能设计、技术路线、实施步骤、交付成果、验收标准、运维保障、数据安全、风险控制、人员分工、进度安排、案例依据、量化指标.

## Content Consistency Matrix
For every功能点, maintain a consistency matrix before writing or reviewing:

| Item | Must Match |
|---|---|
| 功能点名称 | Same business capability throughout the section |
| 实现路径 | Explains architecture/modules/rules/models/templates used to realize the function |
| 核心流程 | Covers every child/sub-point in processing order |
| 功能点描述 | Shows user-visible capability: page, fields, buttons, statuses, lists, outputs, checks |
| 设计图/功能图说明 | Describes what the diagram shows and how it supports the same function |
| 子分点/原子能力 | Each maps to one step in核心流程 and one visible or verifiable result |

Red flag: if实现路径、核心流程、功能点描述、设计图说明 or child points describe different capabilities, stop and rewrite the section around one capability.

## DOCX Proposal Gates

> 📖 详见 [bid-agent-docx-writing](../bid-agent-docx-writing/SKILL.md)

DOCX 标书章节必须满足：正文沿用模板正文样式，标题、题注、表格样式不能混用；题注必须使用 Caption 样式并按所在章节编号规则生成；正式标书图默认黑白/灰度，必须真实替换图片；标题编号通过 `numbering.xml` 自动编号实现，不得手写编号文本；始终写入新版本文件，不覆盖用户源 DOCX。

详细样式规则、编号对齐、XML 检查和图片绑定规则见 bid-agent-docx-writing SKILL.md。

## Diagram And Figure Gates

> 📖 详见 [bid-agent-docx-writing](../bid-agent-docx-writing/SKILL.md)（Diagram 相关规则）

正式标书图默认黑白/灰度，每张图必须清晰可读、尺寸合理、题注由文档系统生成而非嵌入图片。流程图、功能结构图、界面示意图各有适用场景，不得混用。

详细图表类型规则、尺寸要求和导出检查见 bid-agent-docx-writing SKILL.md。

## Feature Figure Placement Gates

> 📖 详见 [bid-docx-feature-figure-workflow](../bid-docx-feature-figure-workflow/SKILL.md)

DOCX 功能点配图必须围绕 `Heading 8` 功能点就近插入，图片服务于相邻正文中的同一业务能力，不得集中堆放在章节开头。涉及主页面、按钮触发详情页、抽屉、弹窗或审核状态页时，应按业务动作拆成多张图，并用红框标注重点业务区域。题注必须使用 WPS/Word `Caption` 样式，图片段和题注段保持相邻，并生成校验报告。

## Government HTML Demo Gates

> 📖 详见 [gov-demo-html-workflow](../gov-demo-html-workflow/SKILL.md)

政务 HTML demo 必须呈现为蓝白低饱和的政务业务系统界面，而非营销页、PPT 页或开发说明。每页一个核心业务职能，工作流按业务模块拆分为多个页面，截图必须通过桌面级视觉检查。

详细页面结构、配色规范、业务模块拆分和截图验收规则见 gov-demo-html-workflow SKILL.md。

## Red-Flag Stop Gate
Stop delivery and fix before final response if any item is true:

- The deliverable contains prompt text, internal instructions, subagent notes, tool process, or “根据某文档/根据上下文” leakage.
- Any function point has inconsistent实现路径、核心流程、功能描述、设计图说明, or child points.
- DOCX正文 uses the wrong style or headings/captions are faked as plain text.
- A figure includes caption text inside the image or has duplicate/missing Word captions.
- Flowcharts are colorful when black-white was required, too large, too small, cropped, unreadable, or visually unbalanced.
- HTML looks like a marketing page, PPT slide, or developer mockup rather than a政务业务系统.
- PPT/文稿 generation HTML uses slide canvases, deck previews, chapter pages, “上一章/下一章”, or fixed page numbers as its main experience instead of complete business system modules.
- HTML screenshot is cramped even if technically one screen; dense content should have been split into multiple normal web-app module pages.
- Screenshots were required but not generated or visually checked.
- Long-context assumptions are not recorded and source requirements cannot be traced.
- The output invents unverified qualifications, cases, parameters, dates, legal commitments, staff, prices, or product capabilities.

## Verification Checklist
Use concrete evidence, not confidence:

- Re-read user request and source requirements; list must-have constraints.
- Check final files exist at expected paths.
- For DOCX: open with `python-docx` or inspect OOXML; verify headings, body style, captions, image-caption adjacency, and image count.
- For DOCX automatic numbering: verify heading text has no handwritten number in `w:t`, inspect `numbering.xml`/paragraph `numPr`, and confirm the rendered number in WPS/Word when the user reports WPS behavior.
- For diagrams: inspect exported images for grayscale/black-white, size, crop, and readability.
- For HTML: open or screenshot pages; verify links, shared CSS/JS, layout density, color palette, and visible realistic workflow content.
- For PPT/文稿 generation HTML: verify the screenshot still reads as a complete政务业务系统 screen if the generated PPT output itself is removed; module pages should be named as dashboards, ledgers, closure pages, review/export centers, etc., not PPT chapters.
- For content: sample each major section and verify reader-facing language, no internal leakage, and consistency matrix alignment.
- For lightweight package checks: `python scripts/check_bid_delivery.py <file-or-directory>`.
- If a validation command cannot run, report the exact blocker and do not claim the unchecked part passed.

## Forward Test Guidance
When improving this skill pack, test with realistic prompts from [tests/forward-test-cases.md](../../tests/forward-test-cases.md). Prefer a fresh session or subagent so success does not depend on leaked context. A test passes only if the agent chooses the right entry skill, loads the needed specialty skill, names the relevant red-flag gates, and refuses to claim completion without verification evidence.

## Local Project References
Use these as reference patterns; adapt paths for other workspaces:

- DOCX writing skill: [skills/bid-agent-docx-writing/SKILL.md](../bid-agent-docx-writing/SKILL.md)
- Government HTML skill: [skills/gov-demo-html-workflow/SKILL.md](../gov-demo-html-workflow/SKILL.md)
- Screenshot script: [skills/gov-demo-html-workflow/scripts/capture-demo-screenshots.ps1](../gov-demo-html-workflow/scripts/capture-demo-screenshots.ps1)
- General red-flag checker: [scripts/check_bid_delivery.py](../../scripts/check_bid_delivery.py)
- Project-history DOCX numbering reference script: [references/project-scripts/restructure_agents_v21.py](../../references/project-scripts/restructure_agents_v21.py)
- Project-history black-white caption/image reference script: [references/project-scripts/update_v23_bw_captions.py](../../references/project-scripts/update_v23_bw_captions.py)
- Requirement list HTML reference: [outputs/software-image-requirements.html](../../outputs/software-image-requirements.html)

## Final Response Shape
Report briefly:

- what files were created or changed
- what gates were checked
- what command or manual evidence supports the result
- what remains risky or unverified
