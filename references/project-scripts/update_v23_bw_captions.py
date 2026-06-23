from __future__ import annotations

from io import BytesIO
import os
from pathlib import Path
import re
import shutil
import zipfile

from docx import Document
from PIL import Image, ImageOps


def env_path(name: str, default: Path) -> Path:
    return Path(os.environ.get(name, str(default))).expanduser().resolve()


ROOT = env_path("BID_PROJECT_ROOT", Path.cwd())
SOURCE = env_path(
    "BID_SOURCE_DOCX",
    ROOT / "outputs" / "\u667a\u80fd\u4f53\u90e8\u5206-\u4e25\u683c\u54cd\u5e94\u7248-v22-\u529f\u80fd\u56fe\u8bf4\u660e\u589e\u5f3a\u7248.docx",
)
TARGET = env_path(
    "BID_TARGET_DOCX",
    ROOT / "outputs" / "\u667a\u80fd\u4f53\u90e8\u5206-\u4e25\u683c\u54cd\u5e94\u7248-v23-\u9ed1\u767d\u56fe\u9898\u6ce8\u7248.docx",
)


CAPTION_RE = re.compile(r"^\u56fe\s+\d+\.\d+-\d+\s*(.+)$")


def normalize_caption_text(text: str, index: int) -> str:
    match = CAPTION_RE.match(text.strip())
    title = match.group(1).strip() if match else text.strip()
    return f"\u56fe 1.1-{index}{title}"


def update_captions_and_binding() -> None:
    doc = Document(str(SOURCE))
    caption_index = 0
    for i, paragraph in enumerate(doc.paragraphs):
        if "w:drawing" in paragraph._p.xml:
            paragraph.paragraph_format.keep_with_next = True
            paragraph.paragraph_format.keep_together = True
            paragraph.alignment = 1
            continue

        if paragraph.style.name != "Caption":
            continue
        caption_index += 1
        paragraph.text = normalize_caption_text(paragraph.text, caption_index)
        paragraph.style = doc.styles["Caption"]
        paragraph.paragraph_format.keep_together = True
        # Keep the caption attached to the following explanatory paragraph only when it exists.
        if i + 1 < len(doc.paragraphs) and doc.paragraphs[i + 1].style.name not in {"Heading 6", "Heading 7", "Heading 8", "Heading 9"}:
            paragraph.paragraph_format.keep_with_next = True

    if caption_index != 16:
        raise ValueError(f"expected 16 captions, got {caption_index}")
    doc.save(str(TARGET))


def grayscale_image_bytes(raw: bytes, suffix: str) -> bytes:
    with Image.open(BytesIO(raw)) as image:
        image = ImageOps.grayscale(image)
        image = ImageOps.autocontrast(image)
        output = BytesIO()
        fmt = "JPEG" if suffix.lower() in {".jpg", ".jpeg"} else "PNG"
        if fmt == "JPEG":
            image.save(output, format=fmt, quality=95)
        else:
            image.save(output, format=fmt)
        return output.getvalue()


def convert_embedded_images_to_bw() -> int:
    tmp = TARGET.with_suffix(".tmp.docx")
    converted = 0
    with zipfile.ZipFile(TARGET, "r") as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename.startswith("word/media/") and Path(item.filename).suffix.lower() in {".png", ".jpg", ".jpeg"}:
                data = grayscale_image_bytes(data, Path(item.filename).suffix)
                converted += 1
            zout.writestr(item, data)
    tmp.replace(TARGET)
    return converted


def validate() -> None:
    doc = Document(str(TARGET))
    captions = [p.text.strip() for p in doc.paragraphs if p.style.name == "Caption"]
    if len(captions) != 16:
        raise ValueError(f"expected 16 captions after save, got {len(captions)}")
    for idx, text in enumerate(captions, 1):
        expected_prefix = f"\u56fe 1.1-{idx}"
        if not text.startswith(expected_prefix):
            raise ValueError(f"caption {idx} prefix invalid: {text}")

    image_count = 0
    for i, paragraph in enumerate(doc.paragraphs):
        if "w:drawing" not in paragraph._p.xml:
            continue
        image_count += 1
        if i + 1 >= len(doc.paragraphs) or doc.paragraphs[i + 1].style.name != "Caption":
            raise ValueError(f"image-caption adjacency broken at paragraph {i}")
        if paragraph.paragraph_format.keep_with_next is not True:
            raise ValueError(f"image paragraph lacks keep_with_next at paragraph {i}")
        if paragraph.paragraph_format.keep_together is not True:
            raise ValueError(f"image paragraph lacks keep_together at paragraph {i}")
        if doc.paragraphs[i + 1].paragraph_format.keep_together is not True:
            raise ValueError(f"caption paragraph lacks keep_together at paragraph {i + 1}")
    if image_count != 16 or len(doc.inline_shapes) != 16:
        raise ValueError(f"expected 16 images, got {image_count}/{len(doc.inline_shapes)}")


def main() -> None:
    if not SOURCE.exists():
        raise SystemExit(f"source not found: {SOURCE}")
    if TARGET.exists():
        TARGET.unlink()
    shutil.copy2(SOURCE, TARGET)
    update_captions_and_binding()
    converted = convert_embedded_images_to_bw()
    if converted != 16:
        raise ValueError(f"expected 16 converted images, got {converted}")
    validate()
    print(f"saved {TARGET}")
    print(f"converted images: {converted}")


if __name__ == "__main__":
    main()
