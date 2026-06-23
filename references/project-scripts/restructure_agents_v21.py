from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


def env_path(name: str, default: Path) -> Path:
    return Path(os.environ.get(name, str(default))).expanduser().resolve()


ROOT = env_path("BID_PROJECT_ROOT", Path.cwd())
V19_SCRIPT = env_path("BID_V19_SCRIPT", ROOT / "scripts" / "restructure_agents_v19.py")
TARGET = env_path(
    "BID_TARGET_DOCX",
    ROOT / "outputs" / "\u667a\u80fd\u4f53\u90e8\u5206-\u4e25\u683c\u54cd\u5e94\u7248-v22-\u529f\u80fd\u56fe\u8bf4\u660e\u589e\u5f3a\u7248.docx",
)


def load_v19_module():
    module_name = "restructure_agents_v19_for_v21"
    spec = importlib.util.spec_from_file_location(module_name, V19_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load v19 script: {V19_SCRIPT}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


v19 = load_v19_module()
v18 = v19.v18


STYLE_LEVELS = {
    v18.AGENT_STYLE: 5,
    v18.SECTION_STYLE: 6,
    v18.FEATURE_STYLE: 7,
    v18.ATOMIC_STYLE: 8,
}


def ensure_num_pr(parent, ilvl: int, num_id: int = 1) -> None:
    num_pr = parent.find(qn("w:numPr"))
    if num_pr is None:
        num_pr = OxmlElement("w:numPr")
        parent.append(num_pr)

    ilvl_el = num_pr.find(qn("w:ilvl"))
    if ilvl_el is None:
        ilvl_el = OxmlElement("w:ilvl")
        num_pr.append(ilvl_el)
    ilvl_el.set(qn("w:val"), str(ilvl))

    num_id_el = num_pr.find(qn("w:numId"))
    if num_id_el is None:
        num_id_el = OxmlElement("w:numId")
        num_pr.append(num_id_el)
    num_id_el.set(qn("w:val"), str(num_id))


def bind_heading_style_numbering(doc: Document) -> None:
    for style_name, ilvl in STYLE_LEVELS.items():
        style = doc.styles[style_name]
        p_pr = style.element.get_or_add_pPr()
        ensure_num_pr(p_pr, ilvl)


def bind_heading_paragraph_numbering(doc: Document) -> None:
    for paragraph in doc.paragraphs:
        ilvl = STYLE_LEVELS.get(paragraph.style.name)
        if ilvl is None:
            continue
        p_pr = paragraph._p.get_or_add_pPr()
        ensure_num_pr(p_pr, ilvl)


def classify_feature(feature_title: str) -> tuple[str, str, str]:
    if any(key in feature_title for key in ("上传", "接收", "录入", "导入", "输入", "材料")):
        return (
            "软件界面示意图",
            "前端录入组件、文件解析服务、材料校验规则库与任务建档模块组合架构",
            "材料接入"
        )
    if any(key in feature_title for key in ("识别", "抽取", "提取", "解析", "分类", "梳理")):
        return (
            "智能处理流程图",
            "自然语言处理模型、字段抽取规则、语义分类器与结构化结果库组合架构",
            "智能解析"
        )
    if any(key in feature_title for key in ("生成", "起草", "编制", "输出", "导出")):
        return (
            "生成结果界面图",
            "文种模板库、内容生成引擎、版式编排组件与结果导出服务组合架构",
            "成果生成"
        )
    if any(key in feature_title for key in ("校验", "核对", "检查", "口径", "合规", "格式", "流程")):
        return (
            "校验清单界面图",
            "规则引擎、格式校验器、口径比对库与问题定位模块组合架构",
            "合规校验"
        )
    if any(key in feature_title for key in ("模板", "匹配", "适配", "知识库", "调用")):
        return (
            "功能结构关系图",
            "模板匹配引擎、知识库召回服务、场景识别规则与候选方案排序模块组合架构",
            "资源匹配"
        )
    if any(key in feature_title for key in ("交互", "优化", "调整", "确认", "衔接", "闭环")):
        return (
            "交互闭环流程图",
            "在线编辑组件、版本记录服务、流程流转接口与复核反馈模块组合架构",
            "闭环流转"
        )
    return (
        "功能界面示意图",
        "业务规则库、智能处理服务、结果展示组件与操作记录模块组合架构",
        "业务处理"
    )


def action_from_title(title: str) -> str:
    for suffix in ("接收", "上传", "导入", "录入", "抽取", "提取", "识别", "匹配", "明确", "校验", "检查", "核查", "生成", "输出", "导出", "调整", "记录", "召回", "融合", "补充", "统一", "过滤", "分类", "梳理", "提炼"):
        if title.endswith(suffix):
            return suffix
    return "处理"


def build_feature_enhancement(agent_title: str, feature, atomic_points: list) -> list[str]:
    feature_title = feature.title
    image_type, architecture, scene = classify_feature(feature_title)
    atomic_titles = [point.title for point in atomic_points]
    action_groups: dict[str, list[str]] = {}
    for title in atomic_titles:
        action_groups.setdefault(action_from_title(title), []).append(title)

    core_steps = []
    for action, titles in action_groups.items():
        sample = "、".join(titles[:4])
        if len(titles) > 4:
            sample += "等"
        core_steps.append(f"{sample}{action if not sample.endswith(action) else ''}")
    core_text = "；".join(core_steps) if core_steps else f"{feature_title}处理"

    implementation = (
        f"实现路径：{feature_title}采用{architecture}，围绕{agent_title}的{scene}场景形成从业务输入、智能处理、结果校验到成果输出的闭环能力。"
        f"该路径将模板化规则与智能化处理结合，一方面保证公文格式、业务口径和处理链路可解释、可追溯，另一方面通过结构化字段和规则配置提升不同材料、不同场景下的适配能力。"
    )
    process = (
        f"核心流程：系统首先接收或调用与{feature_title}相关的业务材料和配置参数，随后按字段、对象、场景和规则进行结构化处理；"
        f"处理中重点覆盖{core_text}等环节，并将处理结果写入任务数据、过程记录和校验清单；"
        f"最终形成可预览、可编辑、可校验、可流转的功能结果，确保下级原子能力均可在流程中找到对应执行节点。"
    )
    description = (
        f"功能点描述：{feature_title}在软件侧应提供清晰的功能入口、任务状态、处理结果和人工复核区域。"
        f"页面需展示关键字段、来源信息、处理状态、风险或校验结论，并提供查看详情、在线调整、重新校验、结果确认、导出或流转等操作入口，便于用户在同一工作界面完成从处理到确认的闭环操作。"
    )
    figure = (
        f"软件图说明：建议配置“{agent_title}{feature_title}{image_type}”。图中应展示{feature_title}的主页面或处理链路，重点标明输入区、处理区、结果区和操作区；"
        f"如涉及校验或风险状态，应在图中体现通过、不通过、需人工确认等状态区分；如涉及流转，应展示时间线、处理节点和操作记录。图题须紧贴图片下方并使用模板题注样式。"
    )
    return [implementation, process, description, figure]


def rebuild_document_v21(template_doc: Document, intro: list, agents: list) -> None:
    body_style = v18.body_style_name(template_doc)
    v18.clear_document_body(template_doc)

    for paragraph in intro:
        style_name = paragraph.style if paragraph.style in template_doc.styles else body_style
        v18.add_text_paragraph(template_doc, paragraph.text, style_name)

    for agent in agents:
        v18.add_text_paragraph(template_doc, agent.title, v18.AGENT_STYLE)
        demand_text, solution_text = v18.split_overview(agent.overview)
        v18.add_text_paragraph(template_doc, v18.DEMAND_TITLE, v18.SECTION_STYLE)
        v18.add_text_paragraph(template_doc, demand_text, body_style)
        v18.add_text_paragraph(template_doc, v18.SOLUTION_TITLE, v18.SECTION_STYLE)
        v18.add_text_paragraph(template_doc, solution_text, body_style)

        for figure in agent.figures:
            v18.add_picture_paragraph(template_doc, figure)
            v18.add_text_paragraph(template_doc, figure.caption.text, figure.caption.style, keep_together=True)

        for feature in agent.features:
            v18.add_text_paragraph(template_doc, feature.title, v18.FEATURE_STYLE)
            atomic_points = v19.enrich_atomic_points(feature)
            if not atomic_points:
                raise ValueError(f"no atomic points generated for {agent.title} / {feature.title}")
            for paragraph in build_feature_enhancement(agent.title, feature, atomic_points):
                v18.add_text_paragraph(template_doc, paragraph, body_style)
            for point in atomic_points:
                v18.add_text_paragraph(template_doc, v19.numbered_title(0, point.title), v18.ATOMIC_STYLE)
                v18.add_text_paragraph(template_doc, point.detail, body_style)


def main() -> None:
    source_doc = Document(str(v18.SOURCE))
    intro = v18.parse_intro(source_doc)
    agents = v18.parse_agents(source_doc)

    shutil = __import__("shutil")
    shutil.copy2(v18.TEMPLATE, TARGET)
    output_doc = Document(str(TARGET))
    bind_heading_style_numbering(output_doc)
    rebuild_document_v21(output_doc, intro, agents)
    bind_heading_style_numbering(output_doc)
    bind_heading_paragraph_numbering(output_doc)
    output_doc.save(str(TARGET))
    v18.validate_document(TARGET)
    print(f"saved {TARGET}")


if __name__ == "__main__":
    main()
