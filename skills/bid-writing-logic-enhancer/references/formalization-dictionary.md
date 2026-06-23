# Formalization Dictionary

Use this dictionary to convert prompt/review wording into formal bid-response prose.

| Internal / Review Wording | Formal Bid Wording |
|---|---|
| 原子能力 | 具体处理能力 / 关键处理环节 / actual business capability |
| 原子节点 | 细化处理环节 / 业务处理环节 |
| 最小处理节点 | 细化处理环节 |
| 输出与验收口径 | 输出成果与质量校验要求 |
| 交付成果与验收口径 | 交付成果与质量要求 |
| 验收时重点查看 | 质量核查重点包括 |
| 以下按功能点拆分 | remove, or rewrite as “系统围绕相关业务环节形成……” |
| 根据某文档 | remove source phrase; state the business fact directly |
| 根据上下文 | remove; state the conclusion directly |
| 按提示词要求 | remove; state the formal requirement or capability |
| 检查清单 | 校验结果 / 复核记录 / 质量核查结果 |
| 工作稿 / 审核稿 | formal document / proposal text / response content |

## Examples

Bad:

“最小处理节点包括知识库调用，输出与验收口径为输出知识候选、适配结果、补充素材和来源记录。”

Good:

“系统围绕知识库调用建立检索、适配、补充和来源记录环节，形成知识候选、适配结果、补充素材和来源记录。质量核查重点包括补充内容与页面主题的一致性，以及是否存在无依据扩写。”

Bad:

“根据生成的 MD 资料，本节需要拆分原子节点。”

Good:

“本节围绕材料输入、要素识别、正文生成和合规校验细化处理环节，确保每项能力均具备明确输入、处理动作、输出结果和质量校验要求。”

Bad:

“验收时按功能点逐项核查。”

Good:

“质量核查可围绕功能点逐项开展，重点确认业务对象、处理过程、输出结果和后续流转保持一致。”
