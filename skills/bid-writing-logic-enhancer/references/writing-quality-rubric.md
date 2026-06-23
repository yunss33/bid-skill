# Writing Quality Rubric

Use this before delivering any generated or revised bid text.

## Logic
- Does the paragraph answer a real tender requirement?
- Does it name a concrete business object?
- Does it show a sequence, not a pile of features?
- Does it explain why the function exists and how it supports review or use?

## Material Grounding
- Does it mention the input material or source object?
- Does it avoid inventing unconfirmed qualifications, dates, money, parameters, cases, staff, or legal commitments?
- Does every output claim have a plausible source, rule, or process?

## Processing Chain
- Is there a clear action: receive, parse, classify, extract, match, generate, verify, output, hand off?
- Is the action tied to a result: field, draft, report, warning, record, page, table, export?
- Is there a check: format, authority, procedure, consistency, completeness, source traceability?

## Reader-Facing Boundary
- No prompt, system rule, subagent, tool log, author note, or draft-process label.
- No “根据某文档/根据上下文/按提示词”.
- No “原子能力/原子节点/最小处理节点”.
- No “输出与验收口径/交付成果与验收口径/验收时/以下按”.

## Anti-Repetition
- Adjacent function points must not share the same sentence skeleton with only nouns changed.
- Generic phrases like “形成闭环能力” must be supported by concrete input, process, output, and handoff.
- If two paragraphs can be swapped between sections without changing meaning, rewrite them.

## DOCX Readiness
- Text is aligned to existing headings.
- Review-draft labels have been removed.
- Lists are converted to paragraphs unless the final document should contain lists.
- Formatting/font/caption constraints are recorded before write-back.
