---
name: agent-project-delivery
description: Use when delivering a complete concrete function project from bid requirements, including function hierarchy decomposition, prototype pages for leaf nodes, Mermaid diagrams for non-leaf nodes, and quality verification. Triggers include "具体功能项目", "功能原型", "层级架构图", "侧边栏导航", "独立项目交付".
---

# Agent Project Delivery

## Purpose
本 skill 用于从招标文件中的具体功能描述，交付完整的具体功能项目，包括：
1. 功能层级拆解与分类
2. 叶子节点原型页面（政务产品经理交付标准）
3. 非叶子节点 Mermaid 功能层级架构图
4. 质量闸门验证

与 gov-demo-html-workflow 的区别：
- 每个智能体是独立项目，独立文件夹
- 使用侧边栏导航而非顶部导航
- 需要区分叶子节点（原型）和非叶子节点（Mermaid图）
- 需要完整的功能层级拆解

## Core Principles

本 skill 通过 `delivery-pipeline` 间接应用以下核心原则（详见 [principles/](../../principles/)）：

- [内容边界原则](../../principles/content-boundary.md) — 四类内容切分，防止指令混入成品
- [读者视角交付闸门](../../principles/reader-perspective.md) — 确认最终读者，防止作者视角内容泄露
- [反问机制](../../principles/questioning-mechanism.md) — 需求模糊时强制反问
- [物理客观校验](../../principles/physical-validation.md) — 四层校验，防止逻辑成立但现实不可能的结论

## When to Use
- 用户要求从招标文件中的功能模块描述生成交付物
- 用户要求输出原型示意图和功能层级架构图
- 用户要求按具体功能项目标准交付（侧边栏导航、独立文件夹）
- 用户提到"政务产品经理交付研发标准"

---

## Operating Workflow

### Phase 1: 功能层级拆解
1. 从招标文件提取功能层级结构
2. 建立层级树，标注编号（如 2.1.1.1）
3. 区分叶子节点和非叶子节点：
   - **叶子节点**：最底层功能，需要输出原型页面
   - **非叶子节点**：有子级的功能，需要输出 Mermaid 图

### Phase 2: 项目结构规划
每个具体功能项目独立文件夹，结构如下：
```
<agent-name>/
├── style.css              # 共享样式（必须使用下方模板）
├── index.html             # 第一个叶子节点或总览页
├── <leaf-1>.html          # 叶子节点原型页
├── <leaf-2>.html
├── ...
└── diagrams/              # Mermaid 图目录
    ├── <non-leaf-1>.md
    ├── <non-leaf-2>.md
    └── ...
```

### Phase 3: 共享样式创建
**必须使用下方 [Appendix A: style.css 完整模板](#appendix-a-stylecss-完整模板) 中的 CSS**，只修改第一行的系统名称注释。不得自造类名或修改布局结构。

### Phase 4: 原型页面创建（叶子节点）
**必须使用下方 [Appendix B: HTML 页面完整模板](#appendix-b-html-页面完整模板) 中的 HTML 结构**，只替换 `<!-- PAGE CONTENT START -->` 以下的页面内容部分。

### Phase 5: Mermaid 图创建（非叶子节点）
每个非叶子节点创建一个 `.md` 文件，格式：

```markdown
# 编号 名称 — 功能层级架构图

\`\`\`mermaid
graph TD
    A["编号 名称"] --> B["子编号 子名称"]
    A --> C["子编号 子名称"]
    B --> D["孙编号 孙名称"]
\`\`\`
```

### Phase 6: 质量闸门
按 [Appendix D: 质量闸门检查清单](#appendix-d-质量闸门检查清单) 逐项检查。

---

## Appendix A: style.css 完整模板

**使用规则**：完整复制，只修改第一行注释中的系统名称。

```css
/* [系统名称] - 共享样式 */
:root {
  --navy: #1a3a5c;
  --navy-dark: #142e4a;
  --navy-light: #234b73;
  --blue: #2563eb;
  --blue-light: #3b82f6;
  --blue-bg: #eff6ff;
  --gray-50: #f8fafc;
  --gray-100: #f1f5f9;
  --gray-200: #e2e8f0;
  --gray-300: #cbd5e1;
  --gray-400: #94a3b8;
  --gray-500: #64748b;
  --gray-600: #475569;
  --gray-700: #334155;
  --gray-800: #1e293b;
  --red: #dc2626;
  --red-bg: #fef2f2;
  --green: #16a34a;
  --green-bg: #f0fdf4;
  --amber: #d97706;
  --amber-bg: #fffbeb;
  --white: #ffffff;
  --sidebar-width: 220px;
  --shadow: 0 1px 3px rgba(0,0,0,0.08);
  --shadow-md: 0 2px 8px rgba(0,0,0,0.1);
  --radius: 4px;
}

* { margin: 0; padding: 0; box-sizing: border-box; }
body {
  font-family: "Microsoft YaHei", "PingFang SC", -apple-system, sans-serif;
  font-size: 13px;
  color: var(--gray-800);
  background: var(--gray-100);
  line-height: 1.5;
}

/* ========== Sidebar Layout ========== */
.layout {
  display: flex;
  min-height: 100vh;
}

/* Sidebar */
.sidebar {
  width: var(--sidebar-width);
  background: var(--navy);
  color: var(--white);
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  z-index: 100;
  display: flex;
  flex-direction: column;
  overflow-y: auto;
}
.sidebar-header {
  padding: 20px 16px 16px;
  border-bottom: 1px solid rgba(255,255,255,0.1);
}
.sidebar-header .system-name {
  font-size: 15px;
  font-weight: 600;
  letter-spacing: 1px;
  line-height: 1.4;
}
.sidebar-header .system-sub {
  font-size: 11px;
  color: rgba(255,255,255,0.5);
  margin-top: 4px;
}

/* Tree Navigation */
.nav-tree {
  padding: 8px 0;
  flex: 1;
}
.nav-tree ul {
  list-style: none;
}
.nav-tree > ul {
  padding: 0;
}
.nav-item {
  position: relative;
}

/* ===== 一级分类标题（固定不折叠） ===== */
.nav-group-title {
  display: flex;
  align-items: center;
  padding: 10px 16px 6px;
  color: rgba(255,255,255,0.45);
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 1px;
  text-transform: uppercase;
  cursor: default;
  user-select: none;
  border-top: 1px solid rgba(255,255,255,0.08);
  margin-top: 4px;
}
.nav-group-title:first-child {
  border-top: none;
  margin-top: 0;
}
.nav-group-title .nav-icon {
  width: 16px;
  text-align: center;
  font-size: 12px;
  opacity: 0.6;
  margin-right: 4px;
}

.nav-link {
  display: flex;
  align-items: center;
  padding: 9px 16px;
  color: rgba(255,255,255,0.75);
  text-decoration: none;
  font-size: 13px;
  transition: all 0.15s;
  cursor: pointer;
  gap: 6px;
  user-select: none;
}
.nav-link:hover {
  background: rgba(255,255,255,0.08);
  color: var(--white);
}
.nav-link.active {
  background: rgba(255,255,255,0.15);
  color: var(--white);
  font-weight: 600;
  border-right: 3px solid var(--blue-light);
}
.nav-link .toggle-icon {
  font-size: 10px;
  margin-left: auto;
  transition: transform 0.2s;
  opacity: 0.5;
}
.nav-link .toggle-icon.open {
  transform: rotate(90deg);
}
.nav-link .nav-icon {
  width: 16px;
  text-align: center;
  font-size: 12px;
  opacity: 0.7;
}

/* Nesting levels */
.nav-tree .level-1 > .nav-item > .nav-link { padding-left: 16px; }
.nav-tree .level-2 { display: none; }
.nav-tree .level-2 > .nav-item > .nav-link { padding-left: 36px; font-size: 12px; }
.nav-tree .level-3 { display: none; }
.nav-tree .level-3 > .nav-item > .nav-link { padding-left: 52px; font-size: 12px; }
.nav-tree .level-2.open,
.nav-tree .level-3.open { display: block; }

/* Sidebar footer */
.sidebar-footer {
  padding: 12px 16px;
  border-top: 1px solid rgba(255,255,255,0.1);
  font-size: 11px;
  color: rgba(255,255,255,0.35);
}

/* ========== Main Content Area ========== */
.main-wrapper {
  margin-left: var(--sidebar-width);
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

/* Breadcrumb Bar */
.breadcrumb-bar {
  background: var(--white);
  border-bottom: 1px solid var(--gray-200);
  padding: 0 24px;
  height: 44px;
  display: flex;
  align-items: center;
  position: sticky;
  top: 0;
  z-index: 50;
}
.breadcrumb {
  font-size: 13px;
  color: var(--gray-500);
}
.breadcrumb a {
  color: var(--gray-500);
  text-decoration: none;
}
.breadcrumb a:hover { color: var(--blue); }
.breadcrumb .sep { margin: 0 6px; color: var(--gray-300); }
.breadcrumb .current { color: var(--gray-700); font-weight: 500; }

/* Content Area */
.content-area {
  padding: 20px 24px;
  flex: 1;
}

/* ========== Page Header ========== */
.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}
.page-header h1 {
  font-size: 18px;
  font-weight: 600;
  color: var(--gray-800);
}
.page-header .actions {
  display: flex;
  gap: 8px;
}

/* ========== Stat Cards ========== */
.stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 20px;
}
.stat-card {
  background: var(--white);
  border: 1px solid var(--gray-200);
  border-radius: var(--radius);
  padding: 16px;
  box-shadow: var(--shadow);
}
.stat-card .stat-label {
  font-size: 12px;
  color: var(--gray-500);
  margin-bottom: 6px;
}
.stat-card .stat-value {
  font-size: 24px;
  font-weight: 700;
  color: var(--gray-800);
}
.stat-card .stat-value .unit {
  font-size: 13px;
  font-weight: 400;
  color: var(--gray-500);
  margin-left: 2px;
}
.stat-card .stat-sub {
  font-size: 11px;
  color: var(--gray-400);
  margin-top: 4px;
}
.stat-card.highlight { border-left: 3px solid var(--blue); }
.stat-card.warn { border-left: 3px solid var(--amber); }
.stat-card.error { border-left: 3px solid var(--red); }
.stat-card.success { border-left: 3px solid var(--green); }

/* ========== Cards ========== */
.card {
  background: var(--white);
  border: 1px solid var(--gray-200);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  margin-bottom: 16px;
}
.card-header {
  padding: 12px 16px;
  border-bottom: 1px solid var(--gray-200);
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.card-header h3 {
  font-size: 14px;
  font-weight: 600;
  color: var(--gray-700);
}
.card-body { padding: 16px; }
.card-footer {
  padding: 12px 16px;
  border-top: 1px solid var(--gray-200);
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 8px;
}

/* ========== Data Source Cards Grid ========== */
.source-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}
.source-card {
  background: var(--white);
  border: 1px solid var(--gray-200);
  border-radius: var(--radius);
  padding: 14px 16px;
  box-shadow: var(--shadow);
  transition: all 0.15s;
}
.source-card:hover {
  border-color: var(--blue);
  box-shadow: var(--shadow-md);
}
.source-card .source-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 10px;
}
.source-card .source-name {
  font-size: 14px;
  font-weight: 600;
  color: var(--gray-800);
}
.source-card .source-info {
  font-size: 12px;
  color: var(--gray-500);
  margin-bottom: 4px;
  display: flex;
  align-items: center;
  gap: 4px;
}
.source-card .source-info .label {
  color: var(--gray-400);
  min-width: 68px;
}
.source-card .source-actions {
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px solid var(--gray-100);
  display: flex;
  gap: 6px;
}

/* ========== Tables ========== */
.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}
.data-table th {
  background: var(--gray-50);
  padding: 9px 12px;
  text-align: left;
  font-weight: 600;
  color: var(--gray-600);
  border-bottom: 1px solid var(--gray-200);
  white-space: nowrap;
  font-size: 12px;
}
.data-table td {
  padding: 9px 12px;
  border-bottom: 1px solid var(--gray-100);
  color: var(--gray-700);
}
.data-table tr:hover { background: var(--gray-50); }
.data-table .text-center { text-align: center; }
.data-table .text-right { text-align: right; }

/* ========== Status Tags ========== */
.tag {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 3px;
  font-size: 11px;
  font-weight: 500;
  line-height: 1.6;
}
.tag-blue { background: var(--blue-bg); color: var(--blue); }
.tag-green { background: var(--green-bg); color: var(--green); }
.tag-red { background: var(--red-bg); color: var(--red); }
.tag-amber { background: var(--amber-bg); color: var(--amber); }
.tag-gray { background: var(--gray-100); color: var(--gray-500); }

/* Status dot */
.status-dot {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 12px;
}
.status-dot::before {
  content: '';
  width: 7px;
  height: 7px;
  border-radius: 50%;
  flex-shrink: 0;
}
.status-dot.online::before { background: var(--green); }
.status-dot.syncing::before { background: var(--blue); }
.status-dot.error::before { background: var(--red); }
.status-dot.offline::before { background: var(--gray-400); }

/* ========== Buttons ========== */
.btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 6px 14px;
  border-radius: var(--radius);
  font-size: 13px;
  border: 1px solid var(--gray-300);
  background: var(--white);
  color: var(--gray-700);
  cursor: pointer;
  text-decoration: none;
  transition: all 0.15s;
  white-space: nowrap;
}
.btn:hover { border-color: var(--blue); color: var(--blue); }
.btn-primary {
  background: var(--blue);
  color: var(--white);
  border-color: var(--blue);
}
.btn-primary:hover { background: var(--blue-light); border-color: var(--blue-light); color: var(--white); }
.btn-sm { padding: 3px 10px; font-size: 12px; }
.btn-success { background: var(--green); color: var(--white); border-color: var(--green); }
.btn-success:hover { opacity: 0.9; color: var(--white); }
.btn-danger { background: var(--white); color: var(--red); border-color: var(--red); }
.btn-danger:hover { background: var(--red-bg); }
.btn-text {
  border: none;
  background: none;
  color: var(--blue);
  padding: 3px 6px;
  font-size: 12px;
}
.btn-text:hover { color: var(--blue-light); background: var(--blue-bg); border-radius: var(--radius); }

/* ========== Forms ========== */
.form-group {
  margin-bottom: 14px;
}
.form-group label {
  display: block;
  font-size: 12px;
  font-weight: 600;
  color: var(--gray-600);
  margin-bottom: 4px;
}
.form-group label .required {
  color: var(--red);
  margin-left: 2px;
}
.form-control {
  width: 100%;
  padding: 7px 10px;
  border: 1px solid var(--gray-300);
  border-radius: var(--radius);
  font-size: 13px;
  color: var(--gray-700);
  background: var(--white);
}
.form-control:focus {
  outline: none;
  border-color: var(--blue);
  box-shadow: 0 0 0 2px rgba(37,99,235,0.1);
}
select.form-control { appearance: auto; }
textarea.form-control { resize: vertical; min-height: 80px; }
.form-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 12px 16px;
}
.form-inline {
  display: flex;
  align-items: center;
  gap: 8px;
}

/* ========== Filter Bar ========== */
.filter-bar {
  display: flex;
  gap: 10px;
  align-items: center;
  flex-wrap: wrap;
  margin-bottom: 12px;
}
.filter-bar .form-control {
  width: auto;
  min-width: 140px;
}
.filter-bar .search-input {
  min-width: 220px;
}

/* ========== Upload Zone ========== */
.upload-zone {
  border: 2px dashed var(--gray-300);
  border-radius: var(--radius);
  padding: 28px;
  text-align: center;
  color: var(--gray-400);
  cursor: pointer;
  transition: all 0.15s;
}
.upload-zone:hover {
  border-color: var(--blue);
  color: var(--blue);
  background: var(--blue-bg);
}
.upload-zone .upload-icon { font-size: 32px; margin-bottom: 8px; }
.upload-zone .upload-text { font-size: 13px; }
.upload-zone .upload-hint { font-size: 11px; margin-top: 4px; color: var(--gray-400); }

/* ========== Grid Layouts ========== */
.grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.grid-3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 16px; }
.grid-2-1 { display: grid; grid-template-columns: 2fr 1fr; gap: 16px; }
.grid-1-2 { display: grid; grid-template-columns: 1fr 2fr; gap: 16px; }

/* ========== Timeline ========== */
.timeline { padding: 0; list-style: none; }
.timeline-item {
  position: relative;
  padding: 0 0 16px 24px;
  border-left: 2px solid var(--gray-200);
}
.timeline-item:last-child { border-left-color: transparent; }
.timeline-item::before {
  content: '';
  position: absolute;
  left: -5px;
  top: 4px;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--blue);
}
.timeline-item .time {
  font-size: 11px;
  color: var(--gray-400);
}
.timeline-item .content {
  font-size: 13px;
  color: var(--gray-700);
}

/* ========== Progress Bar ========== */
.progress-bar {
  height: 6px;
  background: var(--gray-200);
  border-radius: 3px;
  overflow: hidden;
}
.progress-bar .fill {
  height: 100%;
  border-radius: 3px;
  transition: width 0.3s;
}
.progress-bar .fill.blue { background: var(--blue); }
.progress-bar .fill.green { background: var(--green); }
.progress-bar .fill.amber { background: var(--amber); }
.progress-bar .fill.red { background: var(--red); }

/* Health Monitor Bar (CSS-only chart simulation) */
.health-chart {
  display: flex;
  align-items: flex-end;
  gap: 3px;
  height: 60px;
  padding: 4px 0;
}
.health-bar {
  flex: 1;
  background: var(--green);
  border-radius: 2px 2px 0 0;
  min-width: 6px;
  transition: height 0.3s;
  position: relative;
}
.health-bar.warn { background: var(--amber); }
.health-bar.error { background: var(--red); }
.health-labels {
  display: flex;
  gap: 3px;
  margin-top: 4px;
}
.health-labels span {
  flex: 1;
  text-align: center;
  font-size: 9px;
  color: var(--gray-400);
  min-width: 6px;
}

/* ========== Tabs ========== */
.tabs {
  display: flex;
  border-bottom: 1px solid var(--gray-200);
  margin-bottom: 16px;
}
.tab {
  padding: 8px 16px;
  font-size: 13px;
  color: var(--gray-500);
  cursor: pointer;
  border-bottom: 2px solid transparent;
  text-decoration: none;
}
.tab:hover { color: var(--blue); }
.tab.active {
  color: var(--blue);
  border-bottom-color: var(--blue);
  font-weight: 600;
}

/* ========== Section Title ========== */
.section-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--gray-700);
  margin: 20px 0 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid var(--gray-200);
}
.section-title:first-child { margin-top: 0; }

/* ========== Pagination ========== */
.pagination {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 4px;
  margin-top: 12px;
  font-size: 12px;
  color: var(--gray-500);
}
.pagination .page-btn {
  padding: 4px 10px;
  border: 1px solid var(--gray-200);
  border-radius: var(--radius);
  background: var(--white);
  color: var(--gray-600);
  cursor: pointer;
  font-size: 12px;
}
.pagination .page-btn:hover { border-color: var(--blue); color: var(--blue); }
.pagination .page-btn.active {
  background: var(--blue);
  color: var(--white);
  border-color: var(--blue);
}
.pagination .page-info { margin: 0 8px; }

/* ========== Misc ========== */
.text-muted { color: var(--gray-400); }
.text-blue { color: var(--blue); }
.text-green { color: var(--green); }
.text-red { color: var(--red); }
.text-amber { color: var(--amber); }
.mt-8 { margin-top: 8px; }
.mt-12 { margin-top: 12px; }
.mt-16 { margin-top: 16px; }
.mb-8 { margin-bottom: 8px; }
.mb-12 { margin-bottom: 12px; }
.mb-16 { margin-bottom: 16px; }
.flex-between {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

/* ========== Responsive ========== */
@media (max-width: 1400px) {
  .source-grid { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 1200px) {
  .stats-row { grid-template-columns: repeat(2, 1fr); }
  .grid-2, .grid-3, .grid-2-1, .grid-1-2 {
    grid-template-columns: 1fr;
  }
}
@media (max-width: 768px) {
  .sidebar { width: 0; overflow: hidden; }
  .main-wrapper { margin-left: 0; }
  .stats-row { grid-template-columns: 1fr; }
  .source-grid { grid-template-columns: 1fr; }
}
```

---

## Appendix B: HTML 页面完整模板

**使用规则**：完整复制骨架，只替换标注的变量部分和 `<!-- PAGE CONTENT START -->` 以下的内容。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>[页面标题] - [系统名称]</title>
<link rel="stylesheet" href="style.css">
<style>
  /* 页面专属样式（仅当 style.css 中的类不够用时添加） */
</style>
</head>
<body>

<div class="layout">
  <aside class="sidebar">
    <div class="sidebar-header">
      <div class="system-name">[系统名称]</div>
      <div class="system-sub">[English Subtitle]</div>
    </div>
    <nav class="nav-tree">
      <ul>
        <!-- ===== 一级分类：固定标题，不折叠 ===== -->
        <li class="nav-group-title">
          <span class="nav-icon">&#9670;</span>
          [一级分类名]
        </li>
        <!-- ===== 二级菜单：默认全部展开 ===== -->
        <li class="nav-item level-2">
          <div class="nav-link" onclick="toggleNav(this)">
            [二级菜单名]
            <span class="toggle-icon open">&#9654;</span>
          </div>
          <ul class="level-3 open">
            <!-- 叶子节点：用 <a> 标签，当前页加 active -->
            <li class="nav-item">
              <a href="[leaf-file].html" class="nav-link active">[当前页面名]</a>
            </li>
            <li class="nav-item">
              <a href="[leaf-file].html" class="nav-link">[叶子节点名]</a>
            </li>
          </ul>
        </li>

        <!-- ===== 另一个一级分类 ===== -->
        <li class="nav-group-title">
          <span class="nav-icon">&#9670;</span>
          [一级分类名]
        </li>
        <li class="nav-item level-2">
          <div class="nav-link" onclick="toggleNav(this)">
            [二级菜单名]
            <span class="toggle-icon open">&#9654;</span>
          </div>
          <ul class="level-3 open">
            <li class="nav-item">
              <a href="[leaf-file].html" class="nav-link">[叶子节点名]</a>
            </li>
          </ul>
        </li>
      </ul>
    </nav>
    <div class="sidebar-footer">v1.0.0 | [单位名称]</div>
  </aside>
  <div class="main-wrapper">
    <div class="breadcrumb-bar">
      <div class="breadcrumb">
        <a href="[parent].html">[上级菜单]</a>
        <span class="sep">/</span>
        <a href="[parent].html">[当前二级菜单]</a>
        <span class="sep">/</span>
        <span class="current">[当前页面名]</span>
      </div>
    </div>
    <div class="content-area">

      <!-- PAGE CONTENT START -->
      <!-- 以下为页面内容区域，使用 style.css 中定义的类名 -->

      <div class="page-header">
        <h1>[页面标题]</h1>
        <div class="actions">
          <button class="btn">操作按钮</button>
          <button class="btn btn-primary">主要操作</button>
        </div>
      </div>

      <!-- 统计卡片 -->
      <div class="stats-row">
        <div class="stat-card highlight">
          <div class="stat-label">指标名称</div>
          <div class="stat-value">1,234</div>
          <div class="stat-sub">较昨日 +5%</div>
        </div>
        <!-- 更多 stat-card -->
      </div>

      <!-- 数据卡片 -->
      <div class="card">
        <div class="card-header">
          <h3>卡片标题</h3>
          <button class="btn btn-sm btn-primary">操作</button>
        </div>
        <div class="card-body">
          <!-- 筛选栏 -->
          <div class="filter-bar">
            <input type="text" class="form-control search-input" placeholder="搜索...">
            <select class="form-control">
              <option>全部分类</option>
            </select>
          </div>
          <!-- 数据表格 -->
          <table class="data-table">
            <thead>
              <tr>
                <th>列1</th>
                <th>列2</th>
                <th>状态</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>数据</td>
                <td>数据</td>
                <td><span class="tag tag-green">正常</span></td>
                <td><button class="btn-text">查看</button></td>
              </tr>
            </tbody>
          </table>
          <!-- 分页 -->
          <div class="pagination">
            <span class="page-info">共 100 条</span>
            <button class="page-btn">&lt;</button>
            <button class="page-btn active">1</button>
            <button class="page-btn">2</button>
            <button class="page-btn">&gt;</button>
          </div>
        </div>
      </div>

      <!-- PAGE CONTENT END -->

    </div>
  </div>
</div>

<script>
function toggleNav(el) {
  var submenu = el.nextElementSibling;
  if (submenu && submenu.tagName === 'UL') {
    submenu.classList.toggle('open');
    var icon = el.querySelector('.toggle-icon');
    if (icon) icon.classList.toggle('open');
  }
}
</script>
</body>
</html>
```

---

## Appendix C: CSS 类名清单

### 允许使用的类名（style.css 中已定义）

**布局类**：
`layout`, `sidebar`, `sidebar-header`, `system-name`, `system-sub`, `nav-tree`, `nav-item`, `nav-link`, `nav-link active`, `nav-group-title`, `nav-group-title .nav-icon`, `toggle-icon`, `toggle-icon open`, `nav-icon`, `level-2`, `level-3`, `open`, `sidebar-footer`, `main-wrapper`, `breadcrumb-bar`, `breadcrumb`, `sep`, `current`, `content-area`

**页面头部**：
`page-header`, `page-header h1`, `actions`

**统计卡片**：
`stats-row`, `stat-card`, `stat-card highlight`, `stat-card warn`, `stat-card error`, `stat-card success`, `stat-label`, `stat-value`, `stat-sub`, `unit`

**卡片**：
`card`, `card-header`, `card-header h3`, `card-body`, `card-footer`

**数据源卡片**：
`source-grid`, `source-card`, `source-header`, `source-name`, `source-info`, `source-info .label`, `source-actions`

**表格**：
`data-table`, `data-table th`, `data-table td`, `text-center`, `text-right`

**标签**：
`tag`, `tag-blue`, `tag-green`, `tag-red`, `tag-amber`, `tag-gray`

**状态点**：
`status-dot`, `status-dot online`, `status-dot syncing`, `status-dot error`, `status-dot offline`

**按钮**：
`btn`, `btn-primary`, `btn-sm`, `btn-success`, `btn-danger`, `btn-text`

**表单**：
`form-group`, `form-group label`, `required`, `form-control`, `form-row`, `form-inline`

**筛选栏**：
`filter-bar`, `search-input`

**上传区**：
`upload-zone`, `upload-icon`, `upload-text`, `upload-hint`

**网格布局**：
`grid-2`, `grid-3`, `grid-2-1`, `grid-1-2`

**时间线**：
`timeline`, `timeline-item`, `time`, `content`

**进度条**：
`progress-bar`, `fill`, `fill blue`, `fill green`, `fill amber`, `fill red`

**健康监控图**：
`health-chart`, `health-bar`, `health-bar warn`, `health-bar error`, `health-labels`

**标签页**：
`tabs`, `tab`, `tab active`

**段落标题**：
`section-title`

**分页**：
`pagination`, `page-btn`, `page-btn active`, `page-info`

**辅助类**：
`text-muted`, `text-blue`, `text-green`, `text-red`, `text-amber`, `mt-8`, `mt-12`, `mt-16`, `mb-8`, `mb-12`, `mb-16`, `flex-between`

### 禁止使用的类名（style.css 中未定义）

以下类名在 style.css 中**不存在**，使用会导致页面无样式：
- `sidebar-nav` — 应使用 `nav-tree`
- `nav-group` — 应使用 `nav-item`
- `main-content` — 应使用 `main-wrapper`
- `page-content` — 应使用 `content-area`
- `sidebar-menu` — 应使用 `nav-tree`
- `menu-item` — 应使用 `nav-item`
- `menu-link` — 应使用 `nav-link`

---

## Appendix D: 质量闸门检查清单

### 文件完整性
- [ ] 所有叶子节点有对应 HTML 文件
- [ ] 所有非叶子节点有对应 Mermaid `.md` 文件
- [ ] `style.css` 存在且包含完整模板（660+ 行）
- [ ] `diagrams/` 目录存在

### 导航一致性（用 grep 验证）
- [ ] 所有 HTML 文件包含 `class="layout"`
- [ ] 所有 HTML 文件包含 `class="sidebar"`
- [ ] 所有 HTML 文件包含 `class="nav-tree"`
- [ ] 所有 HTML 文件包含 `class="main-wrapper"`
- [ ] 所有 HTML 文件包含 `class="content-area"`
- [ ] 每个 HTML 文件有且仅有一个 `nav-link active`
- [ ] 无禁用类名残留（grep `class="[^"]*(sidebar-nav|nav-group |nav-group"|page-content|main-content)`）

### 内容合规（用 grep 验证）
- [ ] 无 `提示词|根据.*文档|根据.*上下文|AI.*生成|subagent|prompt` 泄露
- [ ] 所有数据为真实政务场景（无 "测试数据"、"xxx"、"placeholder"）

### 功能覆盖
- [ ] 每个叶子节点页面覆盖招标文件要求的全部功能点
- [ ] 每个页面至少包含：统计卡片 + 数据表格 + 操作按钮
- [ ] 页面间链接使用相对路径

### 信息密度与层级标准

> 📖 详见 [principles/information-density.md](../../principles/information-density.md)

所有页面的信息密度和信息层级必须通过逻辑判断达到合理状态，而非机械满足固定数值。

**判断标准：一个不了解背景的人看到这个页面，能否理解它在做什么、当前状态是什么、下一步可以做什么？**

核心要求：
- 每个页面的信息量足以支撑其业务任务
- 数据足以展示结构和多样性（非占位符）
- 视觉层次清晰，信息分组合理
- 侧边栏叶子节点应覆盖所有功能模块对应的页面
- 禁止占位文本（"按钮1/按钮2"、"状态1/状态2"等）

详细判断框架和反模式清单见 principles/information-density.md。

### 页面拆分规则（强制）

> 📖 详见 [principles/page-separation.md](../../principles/page-separation.md)

每个页面只承载一个用户任务，不同业务对象必须拆分到不同页面。

详细规则见 principles/page-separation.md。

### 样式完整性
- [ ] 页面内 `<style>` 只补充不冲突的样式
- [ ] 无内联样式覆盖核心布局（sidebar、nav-tree、main-wrapper）

---

## Appendix E: Subagent 任务书模板

### 通用任务书结构（每个 subagent 必须包含以下信息）

```
你是一个政务产品经理，需要为 [系统名称] 创建原型页面。

## 项目背景
这是投标文件中的功能原型演示。
系统名称：[系统名称]
输出目录：[输出路径]
样式文件：引用同级目录的 style.css（已存在，直接 link 引入）

## 侧边栏导航结构
[从 Appendix B 复制完整的侧边栏 HTML，标注当前页 active]

## 页面布局结构
<body>
<div class="layout">
  <aside class="sidebar">[上面的侧边栏]</aside>
  <div class="main-wrapper">
    <div class="breadcrumb-bar">
      <div class="breadcrumb">
        <a href="...">上级</a><span class="sep">/</span>
        <span class="current">当前页面</span>
      </div>
    </div>
    <div class="content-area">
      <!-- 页面内容 -->
    </div>
  </div>
</div>
</body>

## 你的任务
创建文件：[文件路径]

页面内容要求：
1. [功能点1]
2. [功能点2]
...

## 信息密度要求（必须遵守）

> 📖 详见 [principles/information-density.md](../../principles/information-density.md)

信息密度通过逻辑判断达到合理状态，而非机械满足固定数值。

**判断标准：一个不了解背景的人看到这个页面，能否理解它在做什么、当前状态是什么、下一步可以做什么？**

核心要求：
- 每个页面的信息量足以支撑其业务任务
- 数据足以展示结构和多样性（非占位符）
- 视觉层次清晰，信息分组合理
- 状态标签用真实业务状态（已办结/待审核/超期/异常），不用"正常/测试"
- 时间数据用真实日期格式（2026-06-10），不用"2024-01-01"等明显假数据
- 禁止出现"xxx"、"测试数据"、"placeholder"、"示例"等占位文本
- 每个功能模块有明确业务含义，不是装饰性占位

详细判断框架和反模式清单见 principles/information-density.md。

## 允许使用的 CSS 类名
layout, sidebar, sidebar-header, system-name, system-sub, nav-tree, nav-item, nav-link, nav-link active, nav-group-title, toggle-icon, nav-icon, level-2, level-3, open, sidebar-footer, main-wrapper, breadcrumb-bar, breadcrumb, sep, current, content-area, page-header, stats-row, stat-card, stat-card highlight/warn/error/success, stat-label, stat-value, stat-sub, card, card-header, card-body, card-footer, data-table, tag, tag-blue/green/red/amber/gray, btn, btn-primary, btn-sm, btn-text, form-group, form-control, filter-bar, search-input, grid-2, grid-3, grid-2-1, section-title, pagination, page-btn, tabs, tab, tab active, timeline, timeline-item, upload-zone, progress-bar, status-dot, source-grid, source-card

## 禁止使用的类名
sidebar-nav, nav-group, main-content, page-content, sidebar-menu, menu-item, menu-link

## 页面底部必须包含
<script>
function toggleNav(el) {
  var submenu = el.nextElementSibling;
  if (submenu && submenu.tagName === 'UL') {
    submenu.classList.toggle('open');
    var icon = el.querySelector('.toggle-icon');
    if (icon) icon.classList.toggle('open');
  }
}
</script>

## 质量标准
- 页面必须像真实的政务内网业务系统
- 简洁正式，不使用花哨样式
- 所有数据为中文政务场景，真实可信
- 不包含任何提示词、AI过程、内部说明
- 代码完整可运行
```

---

## Red-Flag Gate
交付前必须检查，任一为 true 则停止修复：
- 页面使用顶部导航而非侧边栏（当要求侧边栏时）
- 侧边栏类名与 style.css 不匹配（grep 禁用类名）
- 叶子节点页面缺少核心业务元素（表格、表单、统计卡片）
- Mermaid 图节点编号与招标文件不一致
- 存在内部泄露（提示词、根据文档、AI生成等）
- 数据为假数据或占位符（如 "测试数据"、"xxx"）

## Reference Implementation
参考项目：`<target-workspace>/web/project-example/`
- 纪检监察智能检核系统
- 5 个叶子节点原型页（index.html, analysis.html, research.html, query.html, stats.html）
- 4 个 Mermaid 功能层级架构图（diagrams/ 目录）
- 侧边栏导航，蓝白政务风格
- style.css 660+ 行完整样式

## Prompt Template
```
请使用 agent-project-delivery skill 处理本次具体功能项目交付。

招标文件功能描述：
[粘贴招标文件中的功能模块描述]

输出目录：[指定输出路径]

交付要求：
1. 功能层级拆解，区分叶子节点和非叶子节点
2. 叶子节点输出原型页面（政务产品经理交付标准）
3. 非叶子节点输出 Mermaid 功能层级架构图
4. 每个智能体独立文件夹，侧边栏导航
5. 质量闸门验证通过
```
