#!/usr/bin/env python3
"""Lightweight red-flag checks for bid delivery artifacts.

This script is intentionally conservative. It reports risks; it does not prove
that a proposal is complete or compliant.
"""

from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


LEAK_PATTERNS = [
    "提示词",
    "系统规则",
    "subagent",
    "工具调用",
    "脚本处理",
    "作者备注",
    "根据上下文",
    "根据A文档",
    "根据 A 文档",
    "按提示词",
    "本文将",
    "本章将",
    "怎么讲",
]

# 读者视角：禁止作者视角内容
AUTHOR_PERSPECTIVE_PATTERNS = [
    "本文介绍",
    "本章讲述",
    "本节将讲",
    "作者认为",
    "我们设计了",
    "我们实现了",
    "制作过程",
    "设计过程",
    "实现流程",
    "技术选型讨论",
    "写作计划",
    "内部规划",
    "检查清单",
    "学习提示",
]

# 物理客观校验：常见不可能陈述
PHYSICAL_IMPOSSIBLE_PATTERNS = [
    "1小时写完",
    "100页标书",
    "100种文件格式",
    "逐行审查代码",
    "100%覆盖",
    "零缺陷",
    "完美无缺",
]

# 页面拆分：禁止在同一页面出现的组合
PAGE_MIX_PATTERNS = [
    ("录入", "列表"),
    ("预览", "配置"),
    ("概览", "明细"),
    ("生成", "导出"),
]

HTML_MARKETING_PATTERNS = [
    "hero",
    "立即体验",
    "了解更多",
    "产品亮点",
    "营销",
]

HTML_GOV_FEATURES = [
    "审批",
    "审核",
    "状态",
    "台账",
    "日志",
    "导出",
    "权限",
    "材料",
    "流程",
]

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8", errors="ignore")


def check_text(path: Path, allow_internal: bool = False) -> list[str]:
    text = read_text(path)
    issues: list[str] = []
    if not allow_internal:
        for pattern in LEAK_PATTERNS:
            if pattern in text:
                issues.append(f"{path}: possible internal/context leakage: {pattern}")
        for pattern in AUTHOR_PERSPECTIVE_PATTERNS:
            if pattern in text:
                issues.append(f"{path}: possible author-perspective content: {pattern}")
        for pattern in PHYSICAL_IMPOSSIBLE_PATTERNS:
            if pattern in text:
                issues.append(f"{path}: possible physically impossible claim: {pattern}")
    return issues


def _collect_palette_text(path: Path) -> str:
    """Collect HTML + linked CSS text for palette/keyword checks."""
    text = read_text(path)
    extras: list[str] = []
    for href in re.findall(
        r'<link[^>]+rel=["\']stylesheet["\'][^>]*href=["\']([^"\']+)["\']',
        text,
        re.I,
    ):
        if href.startswith(("http://", "https://", "//", "data:")):
            continue
        css_path = (path.parent / href).resolve()
        if css_path.is_file():
            try:
                extras.append(read_text(css_path))
            except OSError:
                pass
    return text + "\n" + "\n".join(extras)


def check_html(path: Path, allow_internal: bool = False) -> list[str]:
    text = read_text(path)
    palette_text = _collect_palette_text(path)
    plain = re.sub(r"<[^>]+>", " ", text)
    issues = check_text(path, allow_internal=allow_internal)

    marketing_hits = [p for p in HTML_MARKETING_PATTERNS if p.lower() in text.lower()]
    if marketing_hits:
        issues.append(f"{path}: possible marketing/landing-page language or classes: {', '.join(marketing_hits)}")

    gov_hits = [p for p in HTML_GOV_FEATURES if p in plain]
    if len(gov_hits) < 3:
        issues.append(f"{path}: few government workflow signals found; hits={gov_hits}")

    if not re.search(r"#(?:0b|1d|1e|2563|2f6f|3b82|1677)", palette_text, re.I):
        issues.append(f"{path}: no obvious blue/navy palette token found")

    # 页面拆分检查：禁止不同业务对象混在同一页面
    for pair in PAGE_MIX_PATTERNS:
        if pair[0] in plain and pair[1] in plain:
            issues.append(f"{path}: possible page separation violation: both '{pair[0]}' and '{pair[1]}' found on same page")

    return issues


def docx_paragraph_texts(root: ET.Element) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for p in root.findall(f".//{W}p"):
        texts = [t.text or "" for t in p.findall(f".//{W}t")]
        text = "".join(texts).strip()
        style = ""
        p_style = p.find(f"./{W}pPr/{W}pStyle")
        if p_style is not None:
            style = p_style.attrib.get(f"{W}val", "")
        if text:
            out.append((text, style))
    return out


def check_docx(path: Path, allow_internal: bool = False) -> list[str]:
    issues: list[str] = []
    try:
        with zipfile.ZipFile(path) as zf:
            document_xml = zf.read("word/document.xml")
            media = [n for n in zf.namelist() if n.startswith("word/media/")]
    except Exception as exc:
        return [f"{path}: cannot read DOCX package: {exc}"]

    root = ET.fromstring(document_xml)
    paragraphs = docx_paragraph_texts(root)
    all_text = "\n".join(text for text, _ in paragraphs)

    if not allow_internal:
        for pattern in LEAK_PATTERNS:
            if pattern in all_text:
                issues.append(f"{path}: possible internal/context leakage: {pattern}")

    placeholders = [t for t, _ in paragraphs if t.startswith("【此处插入")]
    captions = [(t, s) for t, s in paragraphs if t.startswith("图 ")]
    fake_captions = [(t, s) for t, s in captions if "Caption" not in s and "题注" not in s]

    if placeholders:
        issues.append(f"{path}: remaining figure placeholders: {len(placeholders)}")
    if fake_captions:
        issues.append(f"{path}: figure captions not using Caption style: {len(fake_captions)}")
    if captions and media and len(captions) != len(media):
        issues.append(f"{path}: caption count ({len(captions)}) differs from media count ({len(media)})")

    return issues


def should_skip_internal_path(path: Path) -> bool:
    """Skip packaged reference artifacts when checking this skill pack itself."""
    packaged_assets = {
        "assets",
        "data",
        "docs",
        "examples",
        "outputs",
        "references",
        "templates",
        "__pycache__",
    }
    return any(part in packaged_assets for part in path.parts)


def iter_targets(paths: list[Path], allow_internal: bool = False) -> list[Path]:
    files: list[Path] = []
    for path in paths:
        if path.is_dir():
            for ext in ("*.md", "*.html", "*.htm", "*.docx", "*.txt"):
                for candidate in path.rglob(ext):
                    if allow_internal and should_skip_internal_path(candidate):
                        continue
                    files.append(candidate)
        elif path.exists():
            files.append(path)
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description="Run lightweight bid delivery red-flag checks.")
    parser.add_argument("paths", nargs="+", type=Path, help="Files or directories to check")
    parser.add_argument(
        "--allow-internal",
        action="store_true",
        help="Allow prompt/test/skill files to contain internal-process terms. Use only for checking the skill pack itself, not final deliverables.",
    )
    args = parser.parse_args()

    issues: list[str] = []
    for path in iter_targets(args.paths, allow_internal=args.allow_internal):
        suffix = path.suffix.lower()
        if suffix in {".md", ".txt"}:
            issues.extend(check_text(path, allow_internal=args.allow_internal))
        elif suffix in {".html", ".htm"}:
            issues.extend(check_html(path, allow_internal=args.allow_internal))
        elif suffix == ".docx":
            issues.extend(check_docx(path, allow_internal=args.allow_internal))

    if issues:
        print("RED FLAGS FOUND:")
        for issue in issues:
            print(f"- {issue}")
        return 1

    print("No red flags found by lightweight checks.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
