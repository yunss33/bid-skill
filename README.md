# Bid Delivery Skill Pack

这是投标交付工作沉淀出的项目级 skill 整合包。目标是把 Excel 表格处理、DOCX 标书写作、政务 HTML demo、设计图/流程图、截图交付、长上下文记录、subagent 审查和红灯门机制统一成一套可复用规范。

## 入口

优先使用：

```text
skills/bid-delivery-quality-gate/SKILL.md
```

该 skill 是总入口。复杂投标交付任务先从它开始，再按交付物类型加载专项 skill。

## 完整流程使用案例

以下案例展示一个完整投标交付任务如何使用本整合包中的全部 skill。假设任务是：采购方上传了招标文件、评分办法、Excel 评分表/响应矩阵、既有素材和 Word 模板，需要形成正式投标响应 DOCX、需求拆解材料、政务 HTML demo、PPT/HTML 演示页、功能点配图和交付前审查结果。

### 0. 启动总入口

所有复杂任务先从 `bid-delivery-quality-gate` 开始，不直接跳到单个专项 skill。

```text
使用本目录的 skills/bid-delivery-quality-gate/SKILL.md 作为总入口处理本次投标交付。
本次目标是根据招标文件、评分办法和 Excel 表格材料，形成正式投标响应 DOCX、需求拆解材料、HTML demo、PPT/HTML 演示页和交付前审查结果。
请先判断最终读者、交付物类型、覆盖范围、材料来源、输出格式和需要调用的专项 skill。
```

`bid-delivery-quality-gate` 负责确认读者、交付物、范围、红灯门、子任务拆分和最终验收路线。

### 1. 创建任务工作区

先创建一个独立任务目录，避免源材料、草稿、HTML、DOCX 和审查记录混在一起。

```powershell
python scripts/create_bid_workspace.py --name "示例项目投标响应" --root outputs
```

建议把材料放入：

```text
outputs/示例项目投标响应/
  00_source/      招标文件、评分办法、Word 模板、既有素材
  01_analysis/    拆解结果、评分点、需求矩阵、Excel 提取结果
  02_drafts/      MD 正文草稿
  03_html_demo/   政务 HTML demo、PPT/HTML 演示页
  04_docx/        DOCX/Word 中间版和交付版
  05_review/      审查意见、红灯门结果、修订记录
  index.md        任务状态索引
```

`delivery-pipeline` 用于规划这条流水线，记录中间产物、阶段状态、跨会话恢复点和防重复规则。

### 2. 拆解招标文件和评分点

当任务需要理解招标文件原文、评分办法、需求实体和隐含约束时，调用 `bid-semantic-decomposer`。

推荐产物：

```text
01_analysis/requirements.md          招标需求清单
01_analysis/scoring-points.md        评分点清单
01_analysis/relationship-map.md      需求-评分点关系
01_analysis/analysis-summary.md      拆解摘要和风险提示
```

如果招标原文包含智能体、软件能力、数据处理、知识库、流程审批等复杂内容，再调用 `bid-agent-feature-decomposer`，把原文扩展成“需求理解 -> 设计方案 -> 功能实现 -> 质量控制”的正文写作骨架。

### 3. 拆分功能点并建立对照

当需要从招标原文中抽取功能点、生成原文与功能点对照表，或把功能实现正文写入 DOCX 时，使用 `智能体功能点拆分`。

推荐产物：

```text
01_analysis/function-points.md              功能点清单
01_analysis/source-function-mapping.html    原文与功能点对照 HTML
02_drafts/function-implementation.md        功能实现正文草稿
```

该阶段的重点是避免把“要求、标准、验收口径”误拆成独立功能点，并确保功能名称是能力名称，不是原文短句复制。

### 4. 处理 Excel 表格与响应矩阵

当材料中包含评分表、需求矩阵、符合性/偏离表、商务响应表、技术响应表、报价表或 CSV/XLSX 工作簿时，使用 `bid-excel-workflow`。

推荐产物：

```text
01_analysis/scoring-points.md          评分点提取结果
01_analysis/requirements-matrix.md     需求矩阵
02_drafts/compliance-response.md       符合性/偏离响应草稿
02_drafts/technical-response.md        技术响应表草稿
```

该阶段只准备可追溯表格内容，不覆盖源 Excel，不伪造评分、报价、资质、日期或人员信息。需要进入 DOCX 的表格，交给 `bid-agent-docx-writing` 做 Word 表格样式和题注/正文衔接检查。

### 5. 撰写正式投标正文

正式正文建议先写成 MD，再转换为 DOCX/Word。正文增强阶段使用 `bid-writing-logic-enhancer` 和 `bid-agent-docx-writing`。

推荐流程：

```text
02_drafts/section-draft.md
  -> bid-writing-logic-enhancer：去除内部说明，改成评标专家可读的正式投标表达
  -> bid-agent-docx-writing：检查标题层级、正文样式、题注规则、表格和图文位置
  -> 04_docx/proposal-draft.docx
```

MD 转 DOCX/Word 的状态记录写入任务 `index.md`，至少记录：

```text
源 MD：02_drafts/section-draft.md
目标 DOCX：04_docx/proposal-draft.docx
模板：00_source/template.docx
转换方式：pandoc / python-docx / WPS 手工转换
样式核验：标题、正文、表格、题注、页眉页脚
待确认项：未确认事实、参数、承诺、业绩、人员安排
```

### 6. 生成政务 HTML demo

当需要评审可查看的软件原型、业务页面或截图素材时，使用 `gov-demo-html-workflow`。

推荐产物：

```text
03_html_demo/gov-demo/index.html
03_html_demo/gov-demo/input.html
03_html_demo/gov-demo/review.html
03_html_demo/gov-demo/export.html
```

页面应呈现蓝白低饱和政务业务系统界面，包含任务台账、材料接收、状态流转、审核记录、权限提示、导出按钮等真实业务元素，不做营销页或 PPT 式大字页面。

如果 HTML demo 需要更细的界面布局、组件状态、视觉密度和可读性优化，调用 `ui-ux-pro-max` 辅助设计信息架构、组件层级、配色和交互细节。

### 7. 生成 PPT/HTML 演示材料

当交付物是演示页、汇报页、课程页或 HTML 版 PPT 时，使用 `html-ppt`。

推荐产物：

```text
03_html_demo/presentation/index.html
03_html_demo/presentation/assets/
```

使用建议：

```text
需要一份面向评标汇报的 HTML 演示页，请使用 skills/html-ppt/SKILL.md。
内容来自 01_analysis/requirements.md 和 02_drafts/section-draft.md。
演示页只展示采购方需求、响应方案、系统能力、实施路径和交付成果，不展示内部写作过程。
```

### 8. 生成具体功能项目原型

当招标内容要求展示“具体功能能力层、过程层、原子节点、叶子节点页面”时，使用 `agent-project-delivery`。

推荐产物：

```text
03_html_demo/agent-project/index.html
03_html_demo/agent-project/diagrams/
03_html_demo/agent-project/pages/
```

该 skill 适合做具体功能项目型交付：一级能力导航、叶子节点业务页面、非叶子节点 Mermaid 架构图、侧边栏导航和独立项目文件夹。

### 9. DOCX 功能点配图和截图插入

当 DOCX 正文需要把 HTML demo 截图、红框标注图、功能界面图插入到对应功能点附近时，使用 `bid-docx-feature-figure-workflow`。

推荐流程：

```text
03_html_demo/gov-demo/         HTML 页面
03_html_demo/screenshots/      页面截图
04_docx/proposal-draft.docx    待插图 Word
  -> 插入图片
  -> 绑定 Word Caption 题注
  -> 检查图文相邻、图片数量、占位符、题注样式
  -> 04_docx/proposal-with-figures.docx
```

图题不要嵌入图片，题注必须由 Word/WPS 的 Caption 样式生成。

### 10. 交付前审查和修订闭环

交付前至少做三类审查：

```text
05_review/content-review.md      正文是否面向评标专家，是否有内部泄露
05_review/format-review.md       DOCX 标题、正文、题注、表格、图片是否合规
05_review/html-review.md         HTML demo 是否像政务业务系统，截图是否可读
```

主线程负责最终裁决；复杂任务可使用独立审查子任务，但子任务过程、检查清单和内部判断不得进入正式投标正文。

### 11. 红灯门和发布前验证

包自身检查：

```powershell
python scripts/self_check.py
python scripts/check_bid_delivery.py --allow-internal .
```

正式交付物检查：

```powershell
python scripts/check_bid_delivery.py outputs/示例项目投标响应/04_docx/proposal-with-figures.docx
python scripts/check_bid_delivery.py outputs/示例项目投标响应/03_html_demo/gov-demo
```

若出现内部提示词、作者视角、上下文泄露、虚假承诺、DOCX 题注错误、HTML 风格偏差、图片/正文不一致等红灯项，先修复再交付。

### 12. 全部 skill 在流程中的位置

| 阶段 | 使用 skill | 作用 |
|---|---|---|
| 总入口 | `bid-delivery-quality-gate` | 判断读者、交付物、范围、红灯门和验收路线 |
| 流水线 | `delivery-pipeline` | 任务拆解、中间产物、跨会话状态和防重复 |
| 招标拆解 | `bid-semantic-decomposer` | 需求、评分点、约束、关系映射 |
| 功能扩写 | `bid-agent-feature-decomposer` | 按能力层、过程层、实现层扩展正文骨架 |
| 功能点对照 | `智能体功能点拆分` | 功能点抽取、原文对照 HTML、功能实现正文 |
| Excel 表格 | `bid-excel-workflow` | 评分表、需求矩阵、符合性/偏离表、响应表、DOCX-ready 表格 |
| 正文增强 | `bid-writing-logic-enhancer` | 把工作稿改为正式投标表达，去除内部痕迹 |
| DOCX 写作 | `bid-agent-docx-writing` | Word 样式、标题编号、题注、表格和图文规则 |
| 政务 demo | `gov-demo-html-workflow` | 蓝白政务业务系统 HTML demo |
| UI 优化 | `ui-ux-pro-max` | HTML 信息架构、组件状态、视觉密度和可读性 |
| 具体功能项目 | `agent-project-delivery` | 具体功能能力层级、叶子节点页面和 Mermaid 图 |
| 演示页 | `html-ppt` | HTML PPT、汇报页、演示模板 |
| 图文插入 | `bid-docx-feature-figure-workflow` | 截图插入 DOCX、红框图、Caption 题注和图文相邻 |

## 安装与搬运

推荐把整个 `bid-delivery-skill-pack` 目录作为一个项目级能力包复制到目标工作区，例如：

```text
<target-workspace>/bid-delivery-skill-pack/
```

使用时在提示词中引用包内总入口：

```text
使用 <target-workspace>/bid-delivery-skill-pack/skills/bid-delivery-quality-gate/SKILL.md 作为总入口。
```

如需让 Codex 自动发现本包 skill，可把包内 `skills/` 下的 skill 文件夹复制到目标环境的项目 `skills/` 目录或 `$CODEX_HOME/skills`。复制后仍建议保留整个包，因为 `prompts/`、`tests/`、`scripts/`、`references/` 提供提示词、测试和检查脚本。

包内路径按相对路径组织。历史项目脚本位于 `references/project-scripts/`，只作为原始项目经验参考，不作为通用执行入口。

本包面向 GitHub 发布。每个 `skills/<skill-name>/` 都应同时包含 `SKILL.md` 和 `agents/openai.yaml`：`SKILL.md` 提供 agent 执行规则，`agents/openai.yaml` 提供 OpenAI/Codex UI 元数据（display name、short description、default prompt）。缺少 agents 元数据时，包级自检应失败。

基础运行依赖：

- Python 3：运行 `scripts/check_bid_delivery.py` 和 `scripts/self_check.py`
- `openpyxl` / `pandas`：仅在需要深度读取或整理 Excel/XLSX/CSV 表格时使用
- `python-docx`：仅在需要深度 DOCX 编辑时使用，轻量检查脚本本身不强依赖
- Chrome/Edge 或 Playwright/Puppeteer：仅在需要 HTML 截图验收时使用

## 工具脚本

### 投标任务工作区创建（create_bid_workspace）

用于为一个投标任务创建标准工作区，并生成 `index.md` 记录源材料、输出、MD 转 DOCX/Word 命令、模板、样式核验和待确认项。脚本默认在当前目录下创建工作区，可用 `--root` 指定输出根目录。

```powershell
# 只预览，不写入
python scripts/create_bid_workspace.py --name "项目名称" --root outputs --dry-run --json

# 创建标准目录和 index.md
python scripts/create_bid_workspace.py --name "项目名称" --root outputs
```

默认目录结构：

```text
<task-root>/
  00_source/
  01_analysis/
  02_drafts/
  03_html_demo/
  04_docx/
  05_review/
  index.md
```

`02_drafts/` 用于 MD 正文草稿，`04_docx/` 用于 MD 转出的 DOCX/Word 中间版和交付版。工作区索引是内部状态记录，不得直接复制进正式投标正文。

### 标点规范化（normalize_punctuation）

WPS/Word 环境下把英文标点批量改为中文标点，覆盖 `.md` / `.html` / `.docx`：

```powershell
# 跑单元测试
python -m unittest tests.test_normalize_punctuation

# 改单个文件（默认输出 .normalized 后缀的新文件，不覆盖源文件）
python scripts/normalize_punctuation.py path\to\file.docx

# 改整个目录、就地写入
python scripts/normalize_punctuation.py path\to\out_dir --in-place

# 输出到指定目录
python scripts/normalize_punctuation.py path\to\file.docx --out-dir path\to\out

# 仅打印将处理哪些文件，不实际写入
python scripts/normalize_punctuation.py path\to\out_dir --dry-run --stats
```

替换范围：

- 简单成对替换：`,` `;` `!` `?` `(` `)` `:` `<` `>` → `，` `；` `！` `？` `（` `）` `：` `《` `》`
- 配对引号：`"` `'` 按前后位置区分，分别替换为 `""` `''`
- 不替换 `.`（保护 `1.2.3` / `file.txt` / `example.com`）

白名单保护（不会被替换）：

- URL、文件路径、Windows 盘符路径
- Markdown 代码块、内联代码
- 题注号 `图 1.1-1` / `表 2.3`
- 行首章节编号 `1.` `1.1` `1.1.1`
- 小数 `1.5`、英文缩写 `e.g.` `i.e.` `Fig.`
- 邮箱地址

WPS 兼容性：

- 只修改 DOCX 中 `word/document.xml` 等正文 XML 里的 `<w:t>` 文本节点
- 跳过 `word/settings.xml` / `word/styles.xml` / `word/numbering.xml` / `word/theme/theme1.xml`，保护样式和自动编号
- 保留 `<?xml version="1.0" encoding="UTF-8"?>` 声明，确保 WPS/Word 正确打开
- 不修改源文件，输出新文件

## 自检

运行 skill pack 自检，验证结构完整性、引用关系、文件存在性：

```powershell
python scripts/self_check.py
```

自检项目：
- 三层架构目录完整性（principles/skills/scripts/prompts/tests）
- principles/ 文件完整性（6 个核心原则文件）
- skills/ 文件存在性（自动发现所有 `skills/*/SKILL.md`）
- skills/ 是否正确引用 principles/
- scripts/ 存在性
- scripts/create_bid_workspace.py 存在性和 Python 语法
- skills/*/agents/openai.yaml 存在性和 UI 元数据
- docs/ 已移除（知识沉淀移到任务文件夹）
- knowledge/ 文件夹存在（工作区根目录）

## 包内结构

```text
bid-delivery-skill-pack/
  AGENTS.md
  README.md
  principles/                    ← 核心原则层（通用方法论）
    content-boundary.md          ← 内容边界原则（四类内容切分 + 指令正文边界）
    reader-perspective.md        ← 读者视角交付闸门
    questioning-mechanism.md     ← 反问机制
    physical-validation.md       ← 物理客观校验
    information-density.md       ← 信息密度与信息层级原则
    page-separation.md           ← 页面拆分原则
    skill-pack-integration-rules.md ← skill 整合包加入与迭代维护规则
  prompts/
    master-prompt.md
  skills/                        ← 交付物专项层
    delivery-pipeline/           ← 工具层（进度追踪、防重复、深度推理）
      SKILL.md
    bid-delivery-quality-gate/   ← 总入口（分流、红灯门、验收）
      SKILL.md
      agents/openai.yaml
    bid-semantic-decomposer/     ← 语义分析（标书阅读理解、需求拆分、关系映射）
      SKILL.md
    bid-excel-workflow/          ← Excel 表格与响应矩阵专项规则
      SKILL.md
      agents/openai.yaml
    bid-agent-docx-writing/      ← DOCX 专项规则
      SKILL.md
    bid-docx-feature-figure-workflow/ ← DOCX 功能点配图专项规则
      SKILL.md
      references/
      scripts/
    gov-demo-html-workflow/      ← HTML 专项规则
      SKILL.md
      scripts/
        capture-demo-screenshots.ps1
    agent-project-delivery/      ← 具体功能项目专项规则
      SKILL.md
    ui-ux-pro-max/               ← UI/UX 专项规则
      SKILL.md
      assets/
      data/
      scripts/
      references/
  scripts/                       ← 工具层
    check_bid_delivery.py        ← 交付物红灯门检查
    create_bid_workspace.py      ← 投标任务工作区 + MD 转 DOCX/Word 索引
    normalize_punctuation.py     ← 英文标点→中文标点（WPS/Word DOCX + MD/HTML）
    self_check.py                ← skill pack 自检
  references/
    project-scripts/
      restructure_agents_v21.py
      update_v23_bw_captions.py
  tests/
    forward-test-cases.md
  outputs/
    software-image-requirements.html
```

**知识沉淀不在 skill 包中**，而是在任务文件夹的 `knowledge/` 目录：

```text
<task-folder>/
  knowledge/                     ← 任务级知识沉淀（跟随任务）
    skill-integration-package.md ← 问题到规则映射、经验教训
    lessons-learned.md           ← 本次会话的经验教训
    decisions.md                 ← 关键决策记录
    exceptions.md                ← 异常处理记录
```

**设计原则：**
- skill 包是工具，应该稳定，可复制到任何项目
- 知识沉淀跟随任务，每次会话可更新
- 不同会话的沉淀不混在同一个文件

## 三层架构

本 skill pack 采用三层架构设计：

| 层级 | 位置 | 职责 | 稳定性 |
|---|---|---|---|
| **核心原则层** | `principles/` | 通用方法论（内容边界、读者视角、反问机制、物理客观校验、信息密度、页面拆分）与包维护规则 | 高，不随交付物类型变化 |
| **交付物专项层** | `skills/` | 各交付物类型的专项规则（Excel/DOCX/HTML/设计图/具体功能项目） | 中，随交付物需求变化 |
| **工具层** | `scripts/` | 检查脚本、截图脚本等工具 | 低，随技术栈变化 |

**引用关系：**
- `delivery-pipeline` 直接引用 `principles/` 中的核心原则
- 其他 skill 通过 `delivery-pipeline` 的推理层间接应用核心原则
- skill 之间不直接引用，避免耦合
- 工具层被 skill 调用，但不拥有规则

**设计原则：**
- 核心原则独立于任何 skill，避免改动 skill 时引入黑天鹅
- 通用方法论不重复实现，所有 skill 统一引用
- 专项规则只关注交付物特有的要求
- 新增或整合 skill 时，按 [Skill 整合包加入规则](principles/skill-pack-integration-rules.md) 同步总入口、README、自检、前向测试和红灯门，避免只复制文件夹导致后续无法迭代

## Skill 的关系

- `delivery-pipeline`：交付流水线规划，负责任务拆解、中间产物持久化（源文档只提取一次）、进度追踪、跨会话恢复、深度推理（引用 principles/ 核心原则）、丰田管理（3定/5W2H/流程化/标准化/自动化）、防重复机制（思维链去重/Skill缓存/上下文摘要/单轮单次约束/重复检测）。多步骤任务优先使用。
- `bid-delivery-quality-gate`：总入口，负责分流、红灯门、读者视角、长上下文记录、subagent 使用和最终验收。
- `bid-semantic-decomposer`：标书语义分析，负责招标文件阅读理解、需求实体抽取（功能需求/技术约束/商务要求/评分标准）、需求-评分点关系映射、需求依赖分析、隐含需求推断、矛盾歧义检测。输出结构化产物（requirements.md、relationship-map.md、analysis-summary.md）供下游 skill 使用。
- `bid-excel-workflow`：投标 Excel 表格处理，负责评分表、需求矩阵、符合性/偏离表、商务响应表、技术响应表、报价表和 CSV/XLSX 工作簿的提取、规范化、追溯记录、DOCX-ready 表格准备和红灯风险识别。
- `bid-agent-docx-writing`：DOCX 标书正文、样式、标题编号、题注、黑白/灰度图、设计图需求清单、设计图信息密度由业务复杂度决定（详见 principles/information-density.md）。
- `bid-docx-feature-figure-workflow`：DOCX 功能点配图、红框重点、主页面+详情页拆图、Caption 题注、图文相邻、自动校验报告。
- `gov-demo-html-workflow`：政务 HTML demo、多页业务流程、蓝白界面、截图脚本和视觉验收、页面信息密度通过逻辑判断达到合理状态（详见 principles/information-density.md）、页面拆分规则（表单/列表/预览/配置/概览/明细必须分开）。
- `ui-ux-pro-max`：UI/UX 设计增强能力，已按本项目要求补充政务业务系统 demo 规则；用于 HTML demo 信息架构、视觉密度、组件状态和截图体验优化。
- `agent-project-delivery`：具体功能项目交付，功能层级拆解、叶子节点原型页、非叶子节点 Mermaid 图、侧边栏导航（一级分类固定不折叠）、独立项目文件夹、页面信息密度标准、页面拆分规则（每页一个用户任务）。
- `bid-writing-logic-enhancer`：标书正文撰写/修改/质量增强，建立业务逻辑和正式正文边界，将提示词、工作稿、原子能力列表、Markdown 分块转为面向评标专家的正式投标正文。撰写模式与修改模式分离。
- `bid-agent-feature-decomposer`：标书原文扩展与智能体功能点三层逻辑扩展（能力层→过程层→实现层），逐条子点走完需求理解/技术方案/功能点拆分/技术实现/质量闸门。
- `智能体功能点拆分`：从标书原文中拆出功能点清单（能力名称而非原文摘抄、同动词合并、层级结构识别），生成原文与功能点对照 HTML，并将功能实现正文写入 DOCX；`bid-agent-feature-decomposer` 的特定子任务工具。

**核心原则引用关系**：
- `delivery-pipeline` 直接引用 `principles/` 中的核心原则
- 其他 skill 通过 `delivery-pipeline` 的推理层间接应用核心原则
- [内容边界原则](principles/content-boundary.md) — 四类内容切分 + 指令正文边界
- [读者视角交付闸门](principles/reader-perspective.md)
- [反问机制](principles/questioning-mechanism.md)
- [物理客观校验](principles/physical-validation.md)
- [信息密度与信息层级原则](principles/information-density.md)
- [页面拆分原则](principles/page-separation.md)
- [Skill 整合包加入规则](principles/skill-pack-integration-rules.md) — 包维护规则，用于新增 skill 的准入、接入、验证和迭代沉淀

## 最小使用提示词

完整提示词见：

```text
prompts/master-prompt.md
```

快速版：

```text
使用本目录的 skills/bid-delivery-quality-gate 作为总入口处理本次投标交付。
先定位源材料、Excel 表格、模板、既有输出和相关脚本，再按交付物类型调用 Excel、DOCX 或 HTML 专项 skill。
成品只面向招标审核人员、评标专家和采购方用户，不得出现提示词、内部过程、subagent 分工、脚本记录或“根据某文档/根据上下文”等来源泄露。
每个功能点必须通过一致性矩阵：实现路径、核心流程、功能点描述、设计图/功能图说明和子分点必须描述同一能力。
正式标书图默认黑白/灰度，图中不要嵌入题注，题注必须由 Word Caption 样式生成并按章节编号。
HTML demo 必须是蓝白政务业务系统界面，按工作流拆页，并截图验收。
交付前执行红灯门和验证清单；无法验证的部分必须明确说明。
```

## 前向测试

测试用例见：

```text
tests/forward-test-cases.md
```

建议在新会话或 subagent 中测试，避免当前上下文泄露正确答案。测试重点是：模型是否先使用总入口、是否按任务加载专项 skill、是否能拦截提示词泄露、DOCX 样式错误、图题错误、HTML 风格偏差、一致性断裂和未验证交付。

## 外部辅助 Skill

这些外部 skill 的关键能力已经蒸馏进本包。若目标环境有它们，可作为增强能力继续使用；没有它们时，本包仍可独立作为规范、提示词、测试和轻量红灯检查使用。

- `bid-docx-figure-polisher`（DOCX 正文格式、术语替换、PNG 插图、题注/占位符/媒体数量校验）
- `skill-creator`（skill frontmatter、简洁说明、渐进式披露、前向测试）
- `Code`（计划、执行、验证、交付的最小闭环）
- `verification-before-completion`（无新鲜验证证据不宣称完成）

## 已整合的外部 Skill

- `ui-ux-pro-max`：来源为外部 Codex skill，并参考用户提供的本地包中的 upstream 元数据。整合包未复制或执行其 CLI/npm 安装器，仅 vendor 化 Codex skill 文件、数据、脚本和参考资料。

## 验证说明

本包以包内自检作为发布前基础质量门。自检会验证目录结构、原则文件、所有 `skills/*/SKILL.md`、所有 `skills/*/agents/openai.yaml`、相对链接、Markdown 本地绝对路径、Python 语法、调度引用、前向测试覆盖以及 `__pycache__` / `*.pyc` 缓存残留。
自检同时包含发布隐私门：检查真实邮箱、本机用户路径、项目绝对路径、常见密钥形态、localhost URL、手机号码、压缩包、Office/PDF 文件以及图片/动图等二进制产物。示例邮箱只允许使用 `example.com` 保留域。

```powershell
python scripts/self_check.py
```

通用红灯门检查：

```powershell
python bid-delivery-skill-pack/scripts/check_bid_delivery.py <file-or-directory>
```

该脚本能检查文本/HTML/DOCX 中的内部提示泄露、HTML 政务特征风险、DOCX 题注/占位符/媒体数量等基础问题。它是红灯筛查，不替代人工审查和真实截图验收。

检查本 skill 包自身时，提示词和测试文件会包含内部术语，应使用：

```powershell
python bid-delivery-skill-pack/scripts/check_bid_delivery.py --allow-internal bid-delivery-skill-pack
```

不要对正式交付物使用 `--allow-internal`。
