---
name: bid-writing-logic-enhancer
description: Use when drafting, rewriting, polishing, or quality-enhancing Chinese bid/proposal text so that sections have strong business logic, concrete material-processing chains, reader-facing formal prose, and no review-draft/internal labels. Triggers include proposal writing, 文档撰写, 文档修改, 质量增强, 文本优化, reducing repetition, avoiding template-like wording, converting prompt notes into formal bid text, or improving logic before DOCX writing.
---

# Bid Writing Logic Enhancer

## Purpose
This skill strengthens the writing layer of bid/proposal deliverables. Use it before writing or revising formal text, especially when source material contains prompts, draft outlines, review notes, atom-level lists, or repeated template-like content.

It has two modes:

- **撰写模式**：create new formal proposal text from requirements and source materials.
- **修改模式**：improve an existing draft while preserving its structure, style, headings, captions, and document constraints.

For DOCX output, use this skill together with [bid-agent-docx-writing](../bid-agent-docx-writing/SKILL.md). This skill decides how the text should be logically written; DOCX skills decide how it should be safely inserted.

## When to Use
- 用户要求撰写投标正文、技术方案、响应章节、智能体方案或功能点说明。
- 用户要求修改、润色、质量增强、降低同质化、减少套模板表达。
- 输入材料包含提示词、检查项、工作稿、审核稿、原子能力列表或 Markdown 分块，需要转为正式投标正文。
- 现有正文存在逻辑断裂、功能点与子能力不一致、只有名词替换、输出结果不清、校验机制缺失等问题。
- 在 DOCX 写回前，需要先确认哪些内容可作为正式正文，哪些只是内部写作结构。
- 用户强调“不要抄格式”“不要套模板”“根据逻辑改写”“给完整版修改版”。

## Core Principles

本 skill 直接应用以下核心原则（详见 [principles/](../../principles/)）：

- [内容边界原则](../../principles/content-boundary.md) — 严格区分四类内容，提示词/工作稿/审核稿/原子能力列表只作内部输入，不得直接写入正式正文
- [读者视角交付闸门](../../principles/reader-perspective.md) — 撰写/修改时始终面向评标专家，移除作者视角和元叙事
- [反问机制](../../principles/questioning-mechanism.md) — 交付范围、读者、业务场景不明确时反问，不自行猜测
- [物理客观校验](../../principles/physical-validation.md) — 段落每条业务表述需通过四层校验

## Read When Needed
- Writing and revision workflow: [references/writing-and-revision-workflow.md](references/writing-and-revision-workflow.md)
- Formalization dictionary: [references/formalization-dictionary.md](references/formalization-dictionary.md)
- Quality review rubric: [references/writing-quality-rubric.md](references/writing-quality-rubric.md)

## Core Rule
Do not start by expanding words. Start by identifying the business logic.

Every formal paragraph should be traceable to at least one of:

- requirement response
- business scenario
- material input
- processing action
- rule/check mechanism
- visible output
- downstream workflow handoff
- quality or compliance result

If a paragraph does not add one of these, remove or rewrite it.

## 撰写模式
Use when creating new text from requirements, notes, prompts, or extracted MD blocks.

1. Identify the final reader and formal deliverable boundary.
2. Separate input into task instruction, reference material, internal work record, and final-body candidate.
3. Extract requirement objects: document type, business scenario, user role, material object, expected output, compliance rule.
4. Build the capability chain:
   `业务场景 → 输入材料 → 处理动作 → 规则/校验 → 可见输出 → 流程衔接 → 质量结果`
5. For each function point, write concrete business processing units, but do not expose internal labels such as “原子能力/原子节点/最小处理节点”.
6. Merge processing units into formal bid prose. Use natural paragraphs, not checklist labels, unless the final carrier explicitly requires a list.
7. Run the quality rubric before delivery.

## 修改模式
Use when improving an existing proposal section.

1. Preserve user-required structure first: title hierarchy, numbering, captions, figures, tables, fonts, and DOCX styles.
2. Diagnose the current text:
   - repeated template sentence?
   - only noun replacement?
   - function point and child points disconnected?
   - lacks material object?
   - lacks output/result?
   - contains review-process labels?
3. Build a paragraph mapping:
   - keep: already specific and reader-facing
   - rewrite: vague, repetitive, or logic-broken
   - remove/merge: duplicated or process-only
   - convert: review note or prompt fragment into formal prose
4. Rewrite with the capability chain and paragraph formula.
5. Re-check formal-body forbidden terms.
6. For DOCX, write only into normal body paragraphs unless the user explicitly approves heading/table/caption changes.

## Paragraph Formula
Use variations of this formula. Do not repeat it mechanically:

`系统围绕[业务对象/材料]开展[处理动作]，重点核验[字段/规则/风险]，形成[输出结果]，并支撑[后续生成/审核/流转/归档]。`

Examples:

- “系统接收会议记录、审议报告和表决结果后，识别会议时间、审议程序和通过情况，形成可追溯的程序字段，为决定决议正文生成和合规校验提供依据。”
- “系统对公开事项的发布依据、公示期限和咨询渠道进行一致性核对，形成口径校验结果，支撑公告发布前的复核确认。”

## Forbidden In Formal Text
Never write these into formal proposal body:

- 原子能力
- 原子节点
- 最小处理节点
- 输出与验收口径
- 交付成果与验收口径
- 验收时
- 以下按
- 拆分
- 提示词
- subagent
- 检查清单
- 工作稿
- 审核稿
- 根据某文档
- 根据上下文
- 系统规则

Convert them to reader-facing expressions using the formalization dictionary.

## Anti-Template Gate
Stop and rewrite if two adjacent function points can swap their nouns and still read correctly.

Each function point must contain at least:

- specific business object
- specific material/input
- specific processing action
- specific output or visible result
- specific check, risk, or downstream handoff

## Handoff To DOCX
Before DOCX writing:

- Provide final text in paragraphs aligned to existing headings.
- Remove review-draft headings unless the existing DOCX already has corresponding headings.
- Mark which parts are safe to replace in normal body paragraphs.
- Record any style/font/caption requirements in the project workstate or pipeline record.
