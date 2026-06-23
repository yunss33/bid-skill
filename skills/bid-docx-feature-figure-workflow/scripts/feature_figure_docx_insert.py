# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse
import json
import re
import shutil
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.shared import Inches
from docx.text.paragraph import Paragraph
from PIL import Image, ImageDraw


def caption_number(text: str) -> int | None:
    m = re.search(r"1\.1-(\d+)", text)
    return int(m.group(1)) if m else None


def insert_after(paragraph: Paragraph, text: str = "", style: str | None = None) -> Paragraph:
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    p = Paragraph(new_p, paragraph._parent)
    if style:
        p.style = style
    if text:
        p.add_run(text)
    return p


def copy_ppr(src: Paragraph | None, dst: Paragraph) -> None:
    if src is None or src._p.pPr is None:
        return
    old = dst._p.pPr
    if old is not None:
        dst._p.remove(old)
    dst._p.insert(0, deepcopy(src._p.pPr))


def get_samples(doc: Document) -> tuple[Paragraph | None, Paragraph | None]:
    caption_sample = next((p for p in doc.paragraphs if p.style.style_id == "12" and caption_number(p.text)), None)
    image_sample = None
    for i, p in enumerate(doc.paragraphs):
        if p.style.style_id == "12" and caption_number(p.text) and i > 0:
            prev = doc.paragraphs[i - 1]
            if "<w:drawing" in prev._p.xml:
                image_sample = prev
                break
    return image_sample, caption_sample


def normalize_body(p: Paragraph) -> None:
    p.style = "Normal"
    p.paragraph_format.keep_with_next = False
    p.paragraph_format.keep_together = False


def normalize_image_paragraph(p: Paragraph, sample: Paragraph | None) -> None:
    copy_ppr(sample, p)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True


def normalize_caption(p: Paragraph, sample: Paragraph | None) -> None:
    p.style = "Caption"
    copy_ppr(sample, p)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True


def find_feature_anchor(doc: Document, agent: str, feature: str) -> Paragraph:
    current_agent = None
    feature_idx = None
    paragraphs = doc.paragraphs
    for i, p in enumerate(paragraphs):
        if p.style.style_id == "8":
            current_agent = p.text.strip()
        elif current_agent == agent and p.style.style_id == "10" and p.text.strip() == feature:
            feature_idx = i
            break
    if feature_idx is None:
        raise RuntimeError(f"feature not found: {agent} / {feature}")

    next_boundary = len(paragraphs)
    for j in range(feature_idx + 1, len(paragraphs)):
        sid = paragraphs[j].style.style_id
        if sid in {"11", "10", "9", "8", "5"}:
            next_boundary = j
            break
    return paragraphs[max(feature_idx, next_boundary - 1)]


def default_boxes(kind: str, width: int, height: int) -> list[tuple[int, int, int, int]]:
    if kind == "drawer":
        return [(900, 82, min(width - 35, 1570), min(height - 90, 1085))]
    return [(242, 108, min(width - 44, 1556), min(height - 345, 855))]


def draw_redbox(src: Path, out: Path, kind: str, boxes: list[list[int]] | None) -> None:
    im = Image.open(src).convert("RGB")
    width, height = im.size
    draw = ImageDraw.Draw(im)
    resolved = [tuple(b) for b in boxes] if boxes else default_boxes(kind, width, height)
    for x1, y1, x2, y2 in resolved:
        x1, y1 = max(0, x1), max(0, y1)
        x2, y2 = min(width - 1, x2), min(height - 1, y2)
        for offset in range(4):
            draw.rectangle((x1 - offset, y1 - offset, x2 + offset, y2 + offset), outline=(220, 38, 38))
    im.save(out)


def lead_text(feature: str) -> str:
    return (
        f"为便于对“{feature}”功能点进行逐项审查，系统对应界面示意图如下，"
        "重点展示该功能点在业务字段、处理状态、校验结果、复核动作和流转输出中的落地方式。"
    )


def post_text(feature: str) -> str:
    return (
        f"上述界面围绕“{feature}”功能点展开，能够对应正文中材料接收、智能处理、"
        "校验反馈、结果确认和流转输出等子功能点，支撑评审人员对该功能点的实际界面、处理闭环和验收证据进行核查。"
    )


def build_redboxes(config: dict) -> list[dict]:
    redbox_dir = Path(config["redbox_dir"])
    redbox_dir.mkdir(parents=True, exist_ok=True)
    manifest = []
    fig_no = int(config.get("figure_start", 17))
    for item in config["features"]:
        for fig in item["figures"]:
            src = Path(fig["src"])
            if not src.exists():
                raise FileNotFoundError(src)
            out = redbox_dir / f"{fig_no:02d}-{src.stem}-redbox.png"
            draw_redbox(src, out, fig.get("kind", "main"), fig.get("boxes"))
            caption = f"图 1.1-{fig_no}{fig['title']}"
            fig["out"] = str(out)
            fig["caption"] = caption
            manifest.append({
                "agent": item["agent"],
                "feature": item["feature"],
                "source": str(src),
                "file": str(out),
                "caption": caption,
            })
            fig_no += 1
    manifest_path = redbox_dir.parent / f"{redbox_dir.name}-manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest


def validate(path: Path, features: list[dict], manifest_count: int) -> dict:
    doc = Document(path)
    captions = []
    current_agent = None
    current_feature = None
    feature_counts = {}
    expected = {(f["agent"], f["feature"]) for f in features}
    for i, p in enumerate(doc.paragraphs):
        if p.style.style_id == "8":
            current_agent = p.text.strip()
        elif p.style.style_id == "10":
            current_feature = (current_agent, p.text.strip())
            if current_feature in expected:
                feature_counts[current_feature] = 0
        n = caption_number(p.text)
        if p.style.style_id == "12" and n:
            row = {
                "idx": i,
                "num": n,
                "text": p.text.strip(),
                "prev_has_drawing": "<w:drawing" in doc.paragraphs[i - 1]._p.xml if i else False,
                "feature": current_feature,
            }
            captions.append(row)
            if n >= 17 and current_feature in feature_counts:
                feature_counts[current_feature] += 1

    new_captions = [c for c in captions if c["num"] >= 17]
    with ZipFile(path) as zf:
        media_count = len([n for n in zf.namelist() if n.startswith("word/media/")])
        document_xml = zf.read("word/document.xml").decode("utf-8", errors="ignore")
    leak_terms = ["提示词", "subagent", "生成过程", "根据上下文", "截图", "作者备注", "工作记录", "HTML"]
    return {
        "paragraphs": len(doc.paragraphs),
        "inline_shapes": len(doc.inline_shapes),
        "media_count": media_count,
        "manifest_count": manifest_count,
        "new_caption_count": len(new_captions),
        "adjacency_errors": [c for c in new_captions if not c["prev_has_drawing"]],
        "missing_feature_figures": [
            {"agent": a, "feature": f}
            for a, f in sorted(expected)
            if feature_counts.get((a, f), 0) == 0
        ],
        "feature_figure_counts": {f"{a} / {f}": n for (a, f), n in feature_counts.items()},
        "leak_terms_found": [term for term in leak_terms if term in document_xml],
    }


def run(config: dict) -> dict:
    pattern = Path(config["source_docx_glob"])
    source = next(pattern.parent.glob(pattern.name))
    target = Path(config["target_docx"])
    shutil.copy2(source, target)
    manifest = build_redboxes(config)

    doc = Document(target)
    image_sample, caption_sample = get_samples(doc)
    anchors = [
        (item, find_feature_anchor(doc, item["agent"], item["feature"]))
        for item in config["features"]
    ]
    for item, anchor in reversed(anchors):
        feature = item["feature"]
        pre = insert_after(anchor, item.get("lead_text") or lead_text(feature), "Normal")
        normalize_body(pre)
        cursor = pre
        for fig in item["figures"]:
            image_p = insert_after(cursor)
            normalize_image_paragraph(image_p, image_sample)
            image_p.add_run().add_picture(fig["out"], width=Inches(float(config.get("image_width_inches", 6.0))))
            caption_p = insert_after(image_p, fig["caption"], "Caption")
            normalize_caption(caption_p, caption_sample)
            cursor = caption_p
        post = insert_after(cursor, item.get("post_text") or post_text(feature), "Normal")
        normalize_body(post)

    doc.save(target)
    report = validate(target, config["features"], len(manifest))
    report["source"] = str(source)
    report["target"] = str(target)
    report_path = Path(config.get("report_json") or target.with_suffix(".validation.json"))
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    args = parser.parse_args()
    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    print(json.dumps(run(config), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

