---
name: bid-excel-workflow
description: Use when bid/proposal work involves Excel or spreadsheet files, including scoring tables, requirement matrices, compliance response tables, business/technical response sheets, function-point mapping workbooks, XLSX/CSV extraction, Excel-to-Markdown tables, and Excel-to-DOCX table preparation. Triggers include Excel, XLSX, CSV, spreadsheet, score table, scoring matrix, requirement matrix, response table, compliance table, 商务响应表, 技术响应表, 评分表, 需求矩阵, 偏离表, 应答表, 报价表.
---

# Bid Excel Workflow

## Purpose

Use this skill to process spreadsheet materials in bid delivery tasks. The goal is to turn Excel/XLSX/CSV inputs into traceable, reviewable bid artifacts without leaking internal notes or damaging source files.

This skill covers:

1. Scoring table extraction and score-point mapping.
2. Requirement matrix and compliance response table preparation.
3. Business/technical response sheets, deviation tables, and function-point mapping workbooks.
4. Excel-to-Markdown or Excel-to-DOCX table preparation for proposal chapters.
5. Spreadsheet quality checks before the content is used in DOCX, HTML, or review outputs.

This skill does not replace `bid-agent-docx-writing`; it prepares table content and evidence, then hands DOCX insertion and formatting to the DOCX skill.

## Core Principles

Apply the shared principles in [principles/](../../principles/):

- [Content boundary](../../principles/content-boundary.md): spreadsheet notes, extraction logs, formulas, and review traces are internal unless the user explicitly asks for an internal appendix.
- [Reader perspective](../../principles/reader-perspective.md): tables in final deliverables must read as bid responses for reviewers, not as data-cleaning work logs.
- [Questioning mechanism](../../principles/questioning-mechanism.md): ask when workbook purpose, target sheet, row/header meaning, or final output format is unclear.
- [Physical validation](../../principles/physical-validation.md): validate row counts, merged headers, formulas, hidden sheets, and exported table structure against the actual workbook.

## When to Use

- The user provides or references `.xlsx`, `.xlsm`, `.xls`, `.csv`, or spreadsheet-like tables.
- The task mentions scoring tables, score rules, requirement matrices, compliance matrices, deviation tables, response tables,报价表, 商务响应表, 技术响应表, or function-point mapping sheets.
- The workflow needs to convert Excel rows into `requirements.md`, `scoring-points.md`, `source-function-mapping.html`, Markdown tables, or DOCX-ready tables.
- The user asks to merge, clean, normalize, compare, deduplicate, or validate spreadsheet rows for a bid deliverable.
- The user wants Markdown content converted later into DOCX and part of the source content is a spreadsheet table.

## Workflow

### 1. Classify Workbook Role

Identify the workbook role before editing:

| Workbook role | Typical output |
|---|---|
| Scoring table | `01_analysis/scoring-points.md` |
| Requirement matrix | `01_analysis/requirements-matrix.md` |
| Compliance response table | `02_drafts/compliance-response.md` |
| Business response sheet | `02_drafts/business-response.md` |
| Technical response sheet | `02_drafts/technical-response.md` |
| Deviation table | `02_drafts/deviation-table.md` |
| Function-point mapping | `01_analysis/function-point-mapping.md` or HTML mapping |
| Quotation table | Internal extracted summary unless user explicitly asks for price-table drafting |

If the role is unclear, ask the user which sheet is authoritative and what final deliverable should receive the result.

### 2. Preserve Source Files

Never overwrite user source spreadsheets by default.

- Treat uploaded or source Excel files as read-only.
- Write derived outputs to task folders such as `01_analysis/`, `02_drafts/`, or `05_review/`.
- If a cleaned workbook is required, write a new file with a clear suffix such as `*-cleaned.xlsx` or `*-response-draft.xlsx`.
- Record source workbook name, sheet name, row range, and extraction time in the task index or internal review note.

### 3. Inspect Workbook Structure

Before using spreadsheet data, inspect:

- sheet names and likely authoritative sheets;
- header rows, merged cells, frozen panes, filters, hidden rows/columns, and hidden sheets;
- formulas versus displayed values;
- row counts and blank rows;
- columns that contain requirement IDs, scoring item names, score values, response text, evidence, owner, status, or remarks.

For `.xlsx`, prefer structured spreadsheet tooling such as `openpyxl`, `pandas`, or the workspace-provided spreadsheet libraries. For `.csv`, detect encoding and delimiter before parsing.

### 4. Normalize Bid Tables

Normalize spreadsheet contents into a stable table model:

```text
row_id
source_sheet
source_row
requirement_id
requirement_text
scoring_point
score_value
response_strategy
evidence_or_material
risk_or_gap
status
```

Use only columns that exist or can be safely inferred. Do not invent scores, commitments, certificates, products, dates, prices, or personnel.

### 5. Generate Reader-Facing Table Text

When converting spreadsheet content into formal proposal content:

- Use formal bid language, not extraction labels.
- Keep internal columns such as `source_row`, `risk_or_gap`, `formula`, or `review_note` out of final deliverables unless requested as an internal review appendix.
- Do not include 提示词, subagent assignments, 根据上下文, tool logs, extraction process notes, or reviewer-only comments in formal bid tables or proposal prose.
- Rewrite spreadsheet fragments into complete response statements where needed.
- Preserve traceability internally so each response row can be checked against the source sheet.

For DOCX output, hand the DOCX-ready table to `bid-agent-docx-writing` and require Word table style verification.

### 6. Validate Before Handoff

Before handing content to DOCX/HTML/review skills, verify:

- row count after filtering matches expected scope;
- required columns are present or missing columns are listed as risks;
- merged headers were not dropped;
- formulas were handled intentionally as values or formulas;
- no hidden sheet or hidden row contains authoritative content that was skipped;
- numbers, dates, percentages, and score values are preserved correctly;
- final table has no prompt text, extraction logs, or internal review labels.

## Common Handoffs

| From Excel task | Handoff target |
|---|---|
| scoring table extraction | `bid-semantic-decomposer` or `bid-agent-feature-decomposer` |
| compliance response text | `bid-writing-logic-enhancer` |
| DOCX table insertion | `bid-agent-docx-writing` |
| function-point evidence table | `智能体功能点拆分` |
| review matrix | `bid-delivery-quality-gate` |
| HTML comparison table | `gov-demo-html-workflow` or `html-ppt` |

## Red Flags

Stop and fix before delivery when:

- the workbook contains hidden sheets or hidden rows that may affect conclusions and were not inspected;
- merged headers make column meaning ambiguous;
- score values or compliance conclusions are inferred without source evidence;
- formulas are copied as stale values without noting the method;
- a final DOCX/HTML table contains internal extraction fields, formulas, prompt text, or review notes;
- source spreadsheets would be overwritten;
- price, qualification, personnel, dates, or legal commitments are created without explicit source support.

## Verification Checklist

- List source workbook, sheet, row range, and output artifact.
- Confirm workbook source was not overwritten.
- Confirm row counts before and after filtering.
- Confirm required columns and missing columns.
- Spot-check at least three rows against the original sheet.
- Run package checks when the spreadsheet-derived content enters a deliverable:

```powershell
python scripts/check_bid_delivery.py <file-or-directory>
```

## Prompt Template

```text
Use $bid-excel-workflow to process the bid spreadsheet materials.

Workbook purpose:
[scoring table / requirement matrix / compliance response table / business response sheet / technical response sheet / deviation table]

Source workbook:
[path or uploaded file name]

Target output:
[analysis markdown / response markdown / DOCX-ready table / review matrix]

Requirements:
- Preserve the source workbook.
- Record sheet names, row ranges, and assumptions.
- Do not invent scores, commitments, prices, qualifications, dates, or personnel.
- Keep extraction logs and review notes out of final bid text.
```
