#!/usr/bin/env python3
"""Normalize English punctuation to Chinese punctuation in bid documents.

Targets WPS/Word DOCX, Markdown and HTML files. Used as part of the
bid-delivery red-flag workflow to make sure proposal deliverables use
the Chinese punctuation expected by reviewers.

Whitelist (protected from replacement):
- URLs (http://, https://, file://)
- File paths (C:\\..., /tmp/..., .\\...)
- Markdown code fences and inline code
- Caption labels (图 1.1-1, 表 2.3)
- Heading numbering at line start (1.1, 1.1.1)
- Decimal numbers (1.5, 0.1)
- Common English abbreviations (e.g., i.e., etc., Fig., No.)
- Email addresses

WPS compatibility:
- DOCX files are processed at the OOXML level. Only <w:t> text nodes
  are touched; <w:instrText>, attributes and structure are preserved.
- The XML declaration is restored after ElementTree serialization so
  WPS treats the package as UTF-8.
- numbering.xml, settings.xml, styles.xml are skipped so that
  automatic numbering and styles are not affected.
"""

from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


# === Replacement Pairs ===
SIMPLE_PAIRS = {
    ",": "，",
    ";": "；",
    "!": "！",
    "?": "？",
    "(": "（",
    ")": "）",
    ":": "：",
}

# Note: "." is intentionally NOT in SIMPLE_PAIRS. Replacing it would corrupt
# version numbers (1.2.3), file extensions (file.txt) and domain names
# (example.com) which are common in proposal body text.

ANGLE_PAIR = {
    "<": "《",
    ">": "》",
}

# Double quote and single quote are handled with paired logic
DOUBLE_QUOTE_EN = '"'
SINGLE_QUOTE_EN = "'"
DOUBLE_QUOTE_LEFT = "\u201C"  # "
DOUBLE_QUOTE_RIGHT = "\u201D"  # "
SINGLE_QUOTE_LEFT = "\u2018"  # '
SINGLE_QUOTE_RIGHT = "\u2019"  # '


# === Whitelist Patterns ===
# Note: the negation classes include BOTH English and Chinese punctuation so
# that a path / URL ends at the first non-URL/path char and the surrounding
# punctuation can be normalized.
PROTECTED_PATTERNS = [
    # URLs (stop at whitespace, English or Chinese punctuation, brackets)
    re.compile(
        r"https?://[^\s,;:.!?\"'()\[\]{}<>，。；：！？（）《》\""
        r"\u201C\u201D\u2018\u2019\u300B>\]]+"
    ),
    # File paths (Windows or POSIX)
    re.compile(
        r"(?:[A-Za-z]:)?[\\/][^\s,;!?\"'()\[\]{}<>，。；：！？（）《》\""
        r"\u201C\u201D\u2018\u2019\u300B]+"
    ),
    # Markdown code fences
    re.compile(r"```[\s\S]*?```"),
    # Markdown inline code
    re.compile(r"`[^`\n]+`"),
    # Caption labels: 图 1.1-1, 表 2.3
    re.compile(r"(?:图|表)\s*\d+(?:\.\d+)*(?:-\d+)?"),
    # Heading numbering at line start: "1.", "1.1 ", "1.1.1 "
    re.compile(r"^\s*\d+(?:\.\d+)*\.?\s", re.MULTILINE),
    # Decimal numbers
    re.compile(r"\b\d+\.\d+\b"),
    # English abbreviations
    re.compile(
        r"\b(?:e\.g|i\.e|etc|vs|Fig|No|Mr|Mrs|Ms|Dr|Inc|Ltd|Co|"
        r"U\.S|U\.K|approx|ca|cf)\.",
        re.IGNORECASE,
    ),
    # Email addresses
    re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
]


# === Word Character Detection ===
def is_word_char(ch: str) -> bool:
    """True for chars that can sit inside a quoted span (CJK, letters, digits)."""
    if not ch:
        return False
    if ch.isalnum():
        return True
    code = ord(ch)
    if 0x4E00 <= code <= 0x9FFF:  # CJK Unified Ideographs
        return True
    if 0x3400 <= code <= 0x4DBF:  # CJK Extension A
        return True
    if 0x20000 <= code <= 0x2A6DF:  # CJK Extension B
        return True
    if 0xF900 <= code <= 0xFAFF:  # CJK Compatibility
        return True
    if 0x3040 <= code <= 0x30FF:  # Hiragana / Katakana
        return True
    if 0xAC00 <= code <= 0xD7AF:  # Hangul
        return True
    return False


# === Paired Quote Replacement ===
def _replace_paired_quotes(
    text: str, en: str, left: str, right: str
) -> tuple[str, int]:
    """Replace English paired quotes with Chinese left/right quotes.

    Heuristic:
    - prev word char + next NOT word char -> closing
    - prev NOT word char + next word char -> opening
    - otherwise alternate by running count
    """
    out = []
    open_count = 0
    close_count = 0
    count = 0
    n = len(text)
    i = 0
    while i < n:
        ch = text[i]
        if ch != en:
            out.append(ch)
            i += 1
            continue
        # peek previous non-whitespace
        prev_ch = ""
        j = i - 1
        while j >= 0 and text[j].isspace():
            j -= 1
        if j >= 0:
            prev_ch = text[j]
        # peek next non-whitespace
        next_ch = ""
        k = i + 1
        while k < n and text[k].isspace():
            k += 1
        if k < n:
            next_ch = text[k]

        is_close_ctx = bool(prev_ch) and is_word_char(prev_ch) and not is_word_char(next_ch)
        is_open_ctx = (not prev_ch or not is_word_char(prev_ch)) and bool(next_ch) and is_word_char(next_ch)

        if is_close_ctx:
            out.append(right)
            close_count += 1
        elif is_open_ctx:
            out.append(left)
            open_count += 1
        else:
            if open_count <= close_count:
                out.append(left)
                open_count += 1
            else:
                out.append(right)
                close_count += 1
        count += 1
        i += 1
    return "".join(out), count


# === Mask / Unmask Protected Spans ===
def _mask_protected(text: str) -> tuple[str, dict[str, str]]:
    """Replace protected spans with placeholders.

    Returns (masked_text, placeholder->original).
    """
    mapping: dict[str, str] = {}
    counter = [0]

    def _save(match: re.Match) -> str:
        key = f"\x00P{counter[0]}\x00"
        counter[0] += 1
        mapping[key] = match.group(0)
        return key

    masked = text
    for pattern in PROTECTED_PATTERNS:
        masked = pattern.sub(_save, masked)
    return masked, mapping


def _unmask_protected(text: str, mapping: dict[str, str]) -> str:
    """Restore placeholders with the original spans."""
    for key, span in mapping.items():
        text = text.replace(key, span)
    return text


# === Public Text Normalization ===
def normalize_text(text: str) -> tuple[str, dict[str, int]]:
    """Normalize English punctuation in a single text string.

    Returns (new_text, stats).
    """
    stats = {
        "simple": 0,
        "angle": 0,
        "single_quote": 0,
        "double_quote": 0,
    }
    if not text:
        return text, stats

    masked, mapping = _mask_protected(text)

    for en, zh in SIMPLE_PAIRS.items():
        n = masked.count(en)
        if n:
            masked = masked.replace(en, zh)
            stats["simple"] += n

    for en, zh in ANGLE_PAIR.items():
        n = masked.count(en)
        if n:
            masked = masked.replace(en, zh)
            stats["angle"] += n

    masked, n = _replace_paired_quotes(
        masked, DOUBLE_QUOTE_EN, DOUBLE_QUOTE_LEFT, DOUBLE_QUOTE_RIGHT
    )
    stats["double_quote"] += n

    masked, n = _replace_paired_quotes(
        masked, SINGLE_QUOTE_EN, SINGLE_QUOTE_LEFT, SINGLE_QUOTE_RIGHT
    )
    stats["single_quote"] += n

    result = _unmask_protected(masked, mapping)
    return result, stats


# === DOCX Handling ===
SKIP_DOCX_PARTS = {
    "word/settings.xml",
    "word/styles.xml",
    "word/webSettings.xml",
    "word/fontTable.xml",
    "word/theme/theme1.xml",
    "word/numbering.xml",
    "[Content_Types].xml",
}


def _should_modify_docx_part(name: str) -> bool:
    if name in SKIP_DOCX_PARTS:
        return False
    if not name.endswith(".xml"):
        return False
    if not (name.startswith("word/") or name.startswith("word/embeddings/")):
        return False
    return True


def _normalize_docx_xml(xml_text: str) -> tuple[str, dict[str, int]]:
    """Normalize text content inside a DOCX XML part."""
    stats = {k: 0 for k in ["simple", "angle", "single_quote", "double_quote"]}
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return xml_text, stats

    for t_elem in root.iter(f"{W}t"):
        if not t_elem.text:
            continue
        new_text, s = normalize_text(t_elem.text)
        if new_text != t_elem.text:
            t_elem.text = new_text
            for k, v in s.items():
                stats[k] += v

    new_xml = ET.tostring(root, encoding="unicode")
    if xml_text.startswith("<?xml"):
        decl_match = re.match(r"<\?xml[^?]*\?>\s*", xml_text)
        if decl_match:
            new_xml = decl_match.group(0) + new_xml
    return new_xml, stats


def normalize_docx(src: Path, dst: Path) -> dict[str, int]:
    """Normalize a DOCX file. Writes a new file at dst."""
    grand = {k: 0 for k in ["simple", "angle", "single_quote", "double_quote", "files"]}
    dst.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(src, "r") as zin:
        with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if _should_modify_docx_part(item.filename):
                    try:
                        text = data.decode("utf-8")
                    except UnicodeDecodeError:
                        text = data.decode("utf-8", errors="ignore")
                    new_text, stats = _normalize_docx_xml(text)
                    if new_text != text:
                        data = new_text.encode("utf-8")
                        for k, v in stats.items():
                            grand[k] += v
                        grand["files"] += 1
                zout.writestr(item, data)
    return grand


# === Plain Text Handling ===
def normalize_plain_file(src: Path, dst: Path) -> dict[str, int]:
    """Normalize a plain text file (.md, .html, .htm, .txt)."""
    text = src.read_text(encoding="utf-8", errors="ignore")
    new_text, stats = normalize_text(text)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(new_text, encoding="utf-8")
    if new_text == text:
        for k in stats:
            stats[k] = 0
    return stats


# === CLI ===
SUPPORTED_EXTS = {".md", ".html", ".htm", ".txt", ".docx"}


def _iter_targets(paths: list[Path]) -> list[Path]:
    out: list[Path] = []
    for p in paths:
        if p.is_dir():
            for ext in SUPPORTED_EXTS:
                out.extend(sorted(p.rglob(f"*{ext}")))
        elif p.exists() and p.suffix.lower() in SUPPORTED_EXTS:
            out.append(p)
    return out


def _resolve_dst(src: Path, args: argparse.Namespace) -> Path:
    if args.out_dir:
        return args.out_dir / src.name
    if args.in_place:
        return src
    # default: write sibling with .normalized suffix
    return src.with_suffix(src.suffix + ".normalized")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Normalize English punctuation to Chinese in bid documents."
    )
    parser.add_argument("paths", nargs="+", type=Path, help="Files or directories")
    parser.add_argument(
        "--in-place",
        action="store_true",
        help="Modify files in place (overwrite original).",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        help="Output directory. Default: write alongside input with .normalized suffix.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Report what would change, do not write files.",
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="Print per-file stats.",
    )
    args = parser.parse_args()

    targets = _iter_targets(args.paths)
    if not targets:
        print("No target files found.", file=sys.stderr)
        return 1

    grand = {k: 0 for k in ["simple", "angle", "single_quote", "double_quote", "files"]}
    for src in targets:
        if args.dry_run:
            print(f"[DRY-RUN] {src}")
            continue
        dst = _resolve_dst(src, args)
        if src.suffix.lower() == ".docx":
            stats = normalize_docx(src, dst)
        else:
            stats = normalize_plain_file(src, dst)
        for k, v in stats.items():
            grand[k] += v
        if args.stats:
            print(f"{src}: {stats}")

    print("Total:", grand)
    return 0


if __name__ == "__main__":
    sys.exit(main())
