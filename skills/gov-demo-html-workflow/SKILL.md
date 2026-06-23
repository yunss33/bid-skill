---
name: gov-demo-html-workflow
description: Use when building or improving government-facing HTML demo pages from software requirements, especially multi-page政务业务系统 demos that need professional blue-white layout, realistic workflow screens, end-user/reviewer-facing language, PNG screenshots, and red-flag visual verification for bid/proposal materials. For combined DOCX, diagram, screenshot, and proposal quality-gate work, start with bid-delivery-quality-gate first.
---

# Gov Demo HTML Workflow

## Purpose
Use this skill when the task is to turn a requirement page, bid requirement, or function-node list into professional static HTML demo pages for Chinese government clients. The output is a screenshot-ready业务系统 demo, not a landing page, not a PPT-style presentation, and not a decorative mockup.

复杂投标交付任务应先使用 [bid-delivery-quality-gate](../bid-delivery-quality-gate/SKILL.md) 作为总入口；本 skill 负责 HTML demo、多页工作流、政务风格、截图和视觉验收。

## Core Principles

本 skill 通过 `delivery-pipeline` 间接应用以下核心原则（详见 [principles/](../../principles/)）：

- [内容边界原则](../../principles/content-boundary.md) — 四类内容切分，防止指令混入成品
- [读者视角交付闸门](../../principles/reader-perspective.md) — 确认最终读者，防止作者视角内容泄露
- [反问机制](../../principles/questioning-mechanism.md) — 需求模糊时强制反问
- [物理客观校验](../../principles/physical-validation.md) — 四层校验，防止逻辑成立但现实不可能的结论

## When to Use

- 需要将需求页面、招标要求、功能节点列表转化为政务 HTML demo 页面时
- 需要生成多页业务系统工作流 demo 时
- 需要政务蓝白风格、真实业务场景、截图验收时
- 用户提到"HTML demo"、"政务系统"、"业务系统"、"原型"、"截图"、"蓝白风格"等关键词时
- 复杂投标交付任务应先使用 bid-delivery-quality-gate 作为总入口

## Core Standard
The demo must look like a real政务内网业务系统:
- Use task workbenches, forms, tables, filters, status tags, approval flows, logs, permission hints, source tracing, export lists, and exception states.
- Content must be written for government users, tender reviewers, and business operators. Do not expose prompts, source-file handling, author notes, frontend implementation details, or phrases like "根据 A 文档/根据上下文".
- Split complex workflows into multiple pages. Do not force receiving, parsing, generation, preview, review, and export into one crowded page.
- Keep typography compact and operational. Avoid oversized hero sections, marketing copy, decorative blobs, or "feature explanation" panels.
- Every page should support a realistic screenshot by showing a concrete业务场景, real fields, real statuses, and a clear next action.
- For software requirement demos, prefer a blue-white, low-saturation UI. Use red only for priority/current/error states, green only for pass/success, amber only for warning/pending. Avoid red-gold decorative themes unless explicitly requested.
- Blue-white is the default government palette: white content surfaces, light gray page background, navy/blue navigation, restrained borders, and compact density. If another palette is used, it must be justified by user instruction or source brand constraints.
- Each page must have one primary functional purpose. Do not mix unrelated functions on the same page just to show more content.
- PPT/文稿生成类能力也必须先做成完整业务系统 demo, not PPT-like HTML. Treat it as a政务材料协同编制系统 with workbench, task registration, material parsing, source tracing, situation dashboard, progress ledger, risk closure, review/export, permissions, and logs. Do not make the primary page a slide canvas, chapter slide, or presentation page.
- Screenshot material may span multiple HTML pages/modules. Do not force all content into one screen when it becomes cramped; split by business object and use one normal desktop screenshot per module.
- Do not hard-code "5 pages", "5 chapters", "8 pages", or fixed page numbers unless the source explicitly requires them. Content quality, material sufficiency, and reviewability decide how many pages/modules are needed.

## Information Density Standard（默认高密度）

> 📖 详见 [principles/information-density.md](../../principles/information-density.md)

HTML demo 的信息密度和信息层级必须通过逻辑判断达到合理状态，而非机械满足固定数值。

**判断标准：一个不了解背景的人看到这个页面，能否理解它在做什么、当前状态是什么、下一步可以做什么？**

核心要求：
- 每个页面的信息量足以支撑其业务任务
- 数据足以展示结构和多样性（非占位符）
- 视觉层次清晰，信息分组合理
- 禁止占位文本（"按钮1/按钮2"、"状态1/状态2"等）

详细判断框架和反模式清单见 principles/information-density.md。

## Learned Workflow From This Project
This skill is based on the PPT智能生成 demo workflow built for the project's outputs directory.

Use this pattern when the user asks for “真实场景 demo”, “政务方向 demo”, “截图用页面”, “不要像 PPT”, “不要挤在一页”, or similar requests:

1. Start from the requirement route, not from visual imagination.
   - Read the requirement page data and target agent id.
   - Identify the exact function nodes and what kind of screenshots the document needs.
2. Build the first version as a业务系统, not a presentation page.
   - Do not use a hero-style explanation layout.
   - Do not show a fake PPT report as the main product UI. For PPT/文稿 generation, show the actual system modules that create, validate, trace, review, and export the material. A slide/page preview is allowed only as a bounded component inside a normal业务系统 page, or as a secondary preview when explicitly requested.
3. If the workflow has more than three stages, split into pages immediately.
   - One crowded “all-in-one” page will look unprofessional even if each module is individually plausible.
   - Use shared navigation so the pages feel like one product.
4. Treat feedback like “一眼假”, “太挤”, “不专业” as architecture feedback, not color feedback.
   - “一眼假” usually means missing real business objects: task ids, handlers, units, deadlines, source material, approval states, logs.
   - “太挤” usually means the workflow needs more pages or better page ownership.
   - “不专业” usually means missing operational details: filters, validation, permission boundaries, audit records, export controls.
5. Screenshot before declaring success.
   - Static HTML that looks acceptable in code can fail in the browser due to clipping, poor density, or cramped sections.
   - Generate both normal viewport screenshots and long screenshots when pages exceed one viewport.
6. If feedback says the page is “比例失调”, “内容太紧密”, or “不像正常 web 应用”, treat it as information architecture feedback.
   - First split dense content into multiple business module pages instead of only shrinking font or spacing.
   - Prefer module pages such as “形势研判看板”, “进展跟踪台账”, “风险整改闭环”, “审核导出中心” over “章节页” or “PPT 页”.
   - Each module screenshot should look like a complete web application screen with controls, tables/cards, status, source tracing, and next actions.

## Default Page Set
For a full workflow demo, the common base set is:
1. `*-demo.html` or `*-overview.html`: 总览工作台, with task ledger, filters, to-dos, metrics, recent flow records.
2. `*-input.html`: 需求录入, with core form fields, generation constraints, material upload, validation hints.
3. `*-analysis.html`: 材料解析/大纲确认, with material parsing table, confidence, source links, extracted points, outline editor.
4. `*-preview.html`: 模板预览/结果预览, with template candidates, large preview canvas, page thumbnails, page issue markers.
5. `*-review.html`: 审核导出, with compliance checks, approval flow, export permissions, version records, output checklist.

This is not a fixed page count. For dense workflows or screenshot deliverables, add business module pages such as `*-situation.html`, `*-progress.html`, `*-risk.html`, `*-quality.html`, or `*-permission.html`. For narrow requests, create fewer pages only if the workflow truly has fewer stages. Prefer adding focused module pages over overloading one screen.

## Page Separation Rules（页面拆分规则）

> 📖 详见 [principles/page-separation.md](../../principles/page-separation.md)

每个页面只承载一个用户任务，不同业务对象必须拆分到不同页面。

详细规则见 principles/page-separation.md。

## Workflow
1. Locate the source requirement page or document.
   - Identify the target agent/function id, existing hash route, and any related generated assets.
   - Read the current HTML structure before editing.
2. Define the real业务场景.
   - Use a concrete government scenario, such as常务会议汇报、监督检查、政策公开、工作计划编制.
   - Name real roles, units, statuses, deadlines, and materials.
3. Plan pages by workflow stage.
   - Each page should answer one job: overview, input, analysis, preview, review/export.
   - Do not mix preview canvas, material parsing, and approval export into one dense screen.
   - If a page cannot be named by one clear function, split it.
   - If a page is still too dense after splitting by workflow stage, split again by业务对象/模块, not by artificial PPT chapters.
   - Module page names should sound like real system screens: `形势研判看板`, `工作进展跟踪台账`, `风险隐患整改闭环`, `来源与口径校验`, `导出权限中心`.
4. Implement shared assets.
   - Use one shared CSS file for system chrome, cards, tables, tags, forms, process nav, timelines, preview canvas.
   - Use one shared JS file only for repeated static chrome/navigation if helpful.
5. Build pages.
   - Keep page headers consistent.
   - Add a top政务系统栏 and page-level subnav.
   - Add process navigation between stages.
   - Make every button either link to a reasonable page or be visually secondary if it is non-functional.
6. Connect the requirement page.
   - Add a visible demo link for the relevant agent/function card.
   - If the page uses hash routing, use a robust click handler that resolves the demo page with `new URL(path, location.href.split("#")[0])`.
7. Capture screenshots.
   - Use `scripts/capture-demo-screenshots.ps1` when available.
   - Create normal viewport screenshots and long screenshots when pages exceed one viewport.
8. Review against the quality bar below before saying it is ready.

## Implementation Pattern
For a static HTML demo, prefer this file structure:

```text
outputs/
  <agent>-demo.html
  <agent>-input.html
  <agent>-analysis.html
  <agent>-preview.html
  <agent>-review.html
  <agent>-demo-style.css
  <agent>-demo-common.js
  demo-screenshots/
  demo-screenshots-full/
```

Use `*-demo.html` as the entry page linked from the requirement page. Use shared CSS/JS for navigation, stage process, tags, tables, forms, cards, timelines, and preview canvas. Keep page-specific HTML in each page so screenshots can be reviewed independently.

Recommended navigation:
- Top bar: platform name, module nav, user/department/time.
- Subnav: workflow pages.
- Process bar: requirement input, material analysis, outline confirmation, template preview, review/export.
- Page content: only the current stage’s work.

Recommended realistic data:
- Task number, handler, department, deadline, urgency, scenario.
- Source materials with file type, source unit, parsing method, confidence, and target business module/section. Avoid fixed slide/page numbers unless required by source.
- Validation warnings with clear “待补 / 待核 / 通过” states.
- Approval flow with current node, next node, final export permission.
- Version records with operator, timestamp, operation, and notes.

## Design Rules
- Use restrained政务 software colors: blue-white as the base, low saturation, light gray backgrounds, clear borders, and compact spacing.
- Use navy/header blue for navigation and primary information structure. Use red only for urgent/current/error, green for pass/success, amber for pending/warning, and blue for normal actions.
- Keep the interface reader-facing. Page text should name业务对象、流程状态、审核动作、材料来源、校验结果 and output controls; it should not describe how the HTML was made or how the AI generated the content.
- Cards should have small radii, clear borders, and compact spacing.
- Tables should use fixed headers, clear status tags, and realistic columns.
- Use filters and task ledgers on overview pages.
- Use upload zones, field validation, and material classification on input pages.
- Use confidence, source links, low-confidence warnings, and evidence cards on analysis pages.
- Use preview canvases sparingly. They must not make the page look like a PPT deck. If the deliverable is a software demo screenshot, prefer complete module pages with tables, dashboards, maps, filters, logs, source tracing, and status flows.
- Use approval flow, export permissions, version history, and compliance checks on review pages.
- Keep page content functionally focused. A requirement input page should not also carry review/export blocks; a preview page should not also carry material upload; an audit page should not include full outline editing.
- For PPT/文稿 generation demos, avoid visible wording such as “单章截图”, “上一章/下一章”, “PPT 页面预览”, or “幻灯片画布” unless the user explicitly asks for a PPT preview. Use system terms such as “业务模块演示”, “形势研判看板”, “进展跟踪台账”, and “风险整改闭环”.

## Red-Flag Gate
Stop and revise before delivery if any item is true:

- The page contains prompt text, author notes, frontend implementation notes, generation process, or “根据 A 文档/根据上下文” source leakage.
- The page reads like a PPT slide, marketing page, or feature explanation page instead of a usable government business system.
- PPT/文稿 generation demo pages use slide-like canvases, chapter pages, or deck thumbnails as the main interface instead of complete business system modules.
- The screenshot is technically one screen but visually cramped; content should have been split into multiple module pages.
- The demo hard-codes page/chapter counts or fixed slide/page numbers without source requirements.
- The palette is not white/blue/low-saturation without a user-approved reason.
- One page mixes multiple workflow stages and becomes crowded or hard to explain in one sentence.
- Buttons, filters, forms, tables, status tags, approval flows, logs, or export controls are missing across the demo.
- Screenshot content is clipped, blank, too dense, too small, visually unbalanced, or unreadable.
- Navigation links, hash route handling, shared CSS, or shared JS references are broken.

## Required Checks
Before final response:
- Confirm every expected HTML page exists.
- Confirm all pages reference the shared CSS and shared JS if used.
- Confirm requirement page links to the entry page.
- Confirm navigation between pages works by relative links.
- Confirm screenshots were generated or clearly state why they were not.
- Visually inspect at least the overview, input, preview, and review screenshots when possible.
- Confirm visible text is reader-facing and contains no prompt/source-context leakage.
- Confirm the dominant visual style is blue-white政务 software, not decorative or marketing.

## Review Questions
Ask these before calling the demo ready:
- Would a government staff member recognize this as a work system rather than a proposal slide?
- Can each page be explained in one sentence by its workflow stage?
- Is the page mostly blue-white, low-saturation, and visually restrained?
- Does this page focus on one main function, without mixing multiple workflow stages?
- Are the buttons and navigation plausible, even if static?
- Is there at least one table, one status flow, one audit/approval element, and one source-tracing element across the demo?
- Does the screenshot show useful content above the fold without cramping?
- If the screen is cramped, has the content been split into multiple business module pages rather than compressed?
- For PPT/文稿 generation, would the screenshot still look like a real政务业务系统 if the PPT output itself were removed?
- Is any page trying to explain too many stages at once?
- Are there obvious fake placeholders like “功能说明”, “示范页”, “点击这里”, or decorative copy that a real system would not show?

## Screenshot Guidance
Recommended folders:
- Normal viewport: `outputs/demo-screenshots`
- Long viewport/full-page style: `outputs/demo-screenshots-full`

Recommended viewport sizes:
- Normal screenshot: `1600x1200`
- Long screenshot: `1600x2200`

Use Chrome headless when Playwright/Puppeteer is unavailable. Prefer local `file:///` URLs for static HTML.

## Common Failure Modes
- One giant page with every module crowded together.
- A PPT-like presentation page instead of a business system.
- Treating PPT generation as a PPT deck preview instead of a政务材料编制业务系统.
- Compressing dense content into one screenshot when multiple module pages would be clearer.
- Hard-coding five pages/chapters or fixed slide numbers when content quality should decide the structure.
- Decorative marketing hero instead of a usable workflow.
- Fake buttons with no reasonable navigation.
- No task list, no filters, no approval flow, no logs, no permission boundary.
- Screenshots clipped before the useful content appears.
- Requirement page link breaks because `#agent=...` hash routing swallows the relative link.

## Final Response Shape
State:
- Which pages were created or updated.
- Where screenshots were written.
- What was verified.
- Any remaining risk, especially if visual inspection or browser screenshot was not possible.
