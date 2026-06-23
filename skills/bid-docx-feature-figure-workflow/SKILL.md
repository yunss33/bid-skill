---
name: bid-docx-feature-figure-workflow
description: Use when a Chinese bid/proposal DOCX needs software screenshots or HTML demo images inserted near each functional requirement, especially when images must be red-box annotated, split across multiple pages instead of crowded into one figure, and preserved with WPS/Word Caption style, image-caption adjacency, automatic figure numbering, and validation reports.
---

# Bid Docx Feature Figure Workflow

## Purpose

Use this skill after `bid-delivery-quality-gate` and `bid-agent-docx-writing` when screenshots or HTML demo captures need to become evidence figures inside a proposal DOCX. The core rule is: figures must serve the exact functional point being discussed, not be dumped at the beginning of a section.

## Core Principles

本 skill 通过 `delivery-pipeline` 间接应用以下核心原则（详见 [principles/](../../principles/)）：

- [内容边界原则](../../principles/content-boundary.md) — 防止内部说明、截图处理过程、脚本记录和校验说明进入标书正文
- [读者视角交付闸门](../../principles/reader-perspective.md) — 确保图文只面向招标审核人员、评标专家和采购方用户
- [信息密度与信息层级原则](../../principles/information-density.md) — 按业务复杂度决定主页面、详情页、抽屉或弹窗拆图数量
- [页面拆分原则](../../principles/page-separation.md) — 避免把不同业务对象压缩进同一张截图

## When to Use

- User says the DOCX still has too few figures, figures are clustered, or "same as before".
- A section has many `Heading 8` functional points and `Heading 9` child capabilities.
- One HTML page or app has multiple module pages, drawers, dialogs, or button-triggered states.
- Screenshots need red boxes to mark important areas.
- WPS/Word captions must remain special `Caption` style and stay directly below images.

## Non-Negotiable Rules

- Do not insert all screenshots under `方案设计` or at the start of an agent chapter.
- Insert figures near the relevant `Heading 8` functional point, usually after the feature explanation paragraphs and before the first `Heading 9` child heading.
- If a functional point has many child capabilities, use more than one figure: main workbench plus detail/drawer/dialog page.
- Do not compress unrelated pages into one screenshot; split by business module or user action.
- Do not put captions, instructions, or internal notes inside images.
- Use real Word/WPS `Caption` style for figure titles.
- Keep image paragraph and caption paragraph adjacent. Set image paragraph `keep_with_next=True`; set caption `keep_together=True`.
- Generate a new versioned DOCX; never overwrite the source.

## Workflow

1. Locate the source DOCX, screenshot folders, and any existing figure manifest.
2. Inspect real document structure:
   - agent title style, normally `Heading 6`
   - functional point style, normally `Heading 8`
   - atomic child style, normally `Heading 9`
   - caption style, normally `Caption`
3. Extract all functional points. Treat each `Heading 8` as a coverage target.
4. Build a mapping from each functional point to one or more images:
   - input/receive/register features: workbench + input/detail image
   - identify/extract/analyze features: parsing/detail image
   - generate/draft/output features: result/workbench image
   - validate/check/review features: check workbench + detail/drawer image
   - interaction/optimization/closure features: status/review/flow image
5. Red-box each image only around the relevant business region. Avoid one giant red frame over unrelated content unless the entire panel is the target.
6. Insert for each functional point:
   - body lead-in paragraph
   - image paragraph
   - `Caption` paragraph
   - optional second image and caption
   - body explanation paragraph
7. Validate the output before reporting.

## Mapping Quality Bar

Every `Heading 8` feature should have at least one new figure unless the user explicitly excludes it. Use two figures when:

- the feature includes both list/workbench and detail/drawer processing;
- the HTML requires a button click to reveal key content;
- child capabilities cannot be inspected from the main page alone;
- a single screenshot would be crowded or visually misleading.

Do not use a screenshot just because the filename matches the agent. The figure must show the same business object as the feature heading and nearby paragraphs.

## Script Template

Use `scripts/feature_figure_docx_insert.py` for repeatable insertion. It expects a JSON config with source/target paths, screenshot mappings, and optional red-box coordinates.

Minimal config shape:

```json
{
  "source_docx_glob": "<workspace>/outputs/*.docx",
  "target_docx": "<workspace>/outputs/output-v-next.docx",
  "redbox_dir": "<workspace>/outputs/feature-redboxed",
  "figure_start": 17,
  "features": [
    {
      "agent": "决定决议智能生成",
      "feature": "决策材料输入与标准化处理",
      "figures": [
        {
          "src": "<workspace>/outputs/web-screenshots-v36/01-decision-material.png",
          "title": "决定决议智能生成决策材料输入与标准化处理工作台界面示意图",
          "kind": "main"
        }
      ]
    }
  ]
}
```

Run:

```powershell
$env:PYTHONIOENCODING='utf-8'
python scripts/feature_figure_docx_insert.py --config outputs/feature-map.json
```

## Verification

Verify all of these:

- output DOCX opens with `python-docx`;
- new figure count matches the manifest;
- every mapped `Heading 8` has at least one nearby new figure;
- new captions are sequential and use `Caption` style;
- each new caption's previous paragraph contains a drawing;
- image paragraph and caption paragraph are adjacent;
- no internal leakage terms appear: `内部说明`, `截图处理`, `生成过程`, `工作记录`, `HTML`;
- red-box images are nonblank, readable, normal desktop/web-app proportion, and not overcrowded.

If any functional point still feels under-evidenced, add a feature-specific detail/drawer screenshot instead of enlarging or crowding the existing figure.
