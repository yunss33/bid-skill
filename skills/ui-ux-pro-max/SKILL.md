---
name: ui-ux-pro-max
description: UI/UX design intelligence and implementation guidance for building polished interfaces. Use when the user asks for UI design, UX flows, information architecture, visual style direction, design systems/tokens, component specs, copy/microcopy, accessibility, or to generate/critique/refine frontend UI (HTML/CSS/JS, React, Next.js, Vue, Svelte, Tailwind). Includes workflows for (1) generating new UI layouts and styling, (2) improving existing UI/UX, (3) producing design-system tokens and component guidelines, and (4) turning UX recommendations into concrete code changes.
---

## Purpose

UI/UX 设计智能和实现指导，用于构建精致的界面。提供 UI 设计、UX 流程、信息架构、视觉风格方向、设计系统/tokens、组件规范、文案/微文案、无障碍，或生成/批评/改进前端 UI（HTML/CSS/JS、React、Next.js、Vue、Svelte、Tailwind）。

本 skill 是 vendor 化的外部 skill，已针对政务投标场景适配（政务蓝白风格约束）。

## When to Use

- 用户要求 UI 设计、UX 流程、信息架构、视觉风格方向时
- 需要设计系统/tokens、组件规范、文案/微文案、无障碍指导时
- 需要生成、批评或改进前端 UI（HTML/CSS/JS、React、Next.js、Vue、Svelte、Tailwind）时
- 用户提到"UI 设计"、"UX"、"界面"、"设计系统"、"组件"、"无障碍"等关键词时
- 政务投标场景下，需遵守政务蓝白风格约束（详见 Project Adaptation 章节）

## Core Principles

本 skill 在本项目中通过 `delivery-pipeline` 间接应用以下核心原则（详见 [principles/](../../principles/)）：

- [内容边界原则](../../principles/content-boundary.md) — 区分需求输入、设计产物和实现说明，不把内部工作记录写成 UI 文案
- [读者视角交付闸门](../../principles/reader-perspective.md) — UI 设计面向最终用户/采购方业务人员，避免演示稿、营销页、PPT 风格
- [信息密度与信息层级原则](../../principles/information-density.md) — 信息密度由业务复杂度决定，不机械满足固定数值
- [页面拆分原则](../../principles/page-separation.md) — 每个界面只承载一个用户任务，不同业务对象拆分到不同页面

---

Follow these steps to deliver high-quality UI/UX output with minimal back-and-forth.

## 1) Triage
Ask only what you must to avoid wrong work:
- Target platform: web / iOS / Android / desktop
- Stack (if code changes): React/Next/Vue/Svelte, CSS/Tailwind, component library
- Goal and constraints: conversion, speed, brand vibe, accessibility level (WCAG AA?)
- What you have: screenshot, Figma, repo, URL, user journey

If the user says "全部都要" (design + UX + code + design system), treat it as four deliverables and ship in that order.

## 2) Produce Deliverables (pick what fits)
Always be concrete: name components, states, spacing, typography, and interactions.

- **UI concept + layout**: Provide a clear visual direction, grid, typography, color system, key screens/sections.
- **UX flow**: Map the user journey, critical paths, error/empty/loading states, edge cases.
- **Design system**: Tokens (color/typography/spacing/radius/shadow), component rules, accessibility notes.
- **Implementation plan**: Exact file-level edits, component breakdown, and acceptance criteria.

## 3) Use Bundled Assets
This skill bundles data you can cite for inspiration/standards.

- **Design intelligence data**: Read from `skills/ui-ux-pro-max/assets/data/` when you need palettes, patterns, or UI/UX heuristics.
- **Upstream reference**: If you need more phrasing/examples, consult `skills/ui-ux-pro-max/references/upstream-skill-content.md`.

## 4) Optional Script (Design System Generator)
If you need to quickly generate tokens and page-specific overrides, use the bundled script:

```bash
python3 skills/ui-ux-pro-max/scripts/design_system.py --help
```

Prefer running it when the user wants a structured token output (ASCII-friendly).

## Output Standards
- Default to ASCII-only tokens/variables unless the project already uses Unicode.
- Include: spacing scale, type scale, 2-3 font pair options, color tokens, component states.
- Always cover: empty/loading/error, keyboard navigation, focus states, contrast.

## Project Adaptation: Government Bid Demo UI

When this skill is used inside the bid delivery skill pack, follow the project HTML demo rules first:

- Government-facing screenshots must look like complete business systems, not PPT slides, landing pages, or decorative mockups.
- PPT/document generation products should be represented as document/material collaboration systems: task registration, material parsing, source tracing, situation dashboard, progress ledger, risk closure, review/export, permissions, and logs.
- If a screen becomes dense, split it into multiple business module pages rather than shrinking text or forcing all content into one screenshot.
- Do not hard-code fixed chapter/page counts such as 5 chapters or 8 pages unless the source requires them. Let content quality and reviewability decide the module count.
- Use blue-white low-saturation government UI by default: restrained navigation, white surfaces, light gray background, clear borders, compact but readable density, and semantic status colors.
- Before delivery, inspect desktop screenshots and reject screens that look like PPT pages, have clipped content, unreadable text, broken proportions, or lack real operational objects.
