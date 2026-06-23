"""Unit tests for normalize_punctuation.

Run with:
    python -m unittest tests.test_normalize_punctuation
or
    python tests/test_normalize_punctuation.py
"""

from __future__ import annotations

import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

# Make the scripts/ importable
PACK_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = PACK_ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from normalize_punctuation import (  # noqa: E402
    DOUBLE_QUOTE_LEFT,
    DOUBLE_QUOTE_RIGHT,
    SIMPLE_PAIRS,
    SINGLE_QUOTE_LEFT,
    SINGLE_QUOTE_RIGHT,
    is_word_char,
    normalize_docx,
    normalize_plain_file,
    normalize_text,
)


class IsWordCharTest(unittest.TestCase):
    def test_cjk(self):
        self.assertTrue(is_word_char("中"))
        self.assertTrue(is_word_char("字"))

    def test_letter_digit(self):
        self.assertTrue(is_word_char("a"))
        self.assertTrue(is_word_char("Z"))
        self.assertTrue(is_word_char("5"))

    def test_punct(self):
        self.assertFalse(is_word_char(","))
        self.assertFalse(is_word_char("。"))
        self.assertFalse(is_word_char(" "))
        self.assertFalse(is_word_char(""))

    def test_kana_hangul(self):
        self.assertTrue(is_word_char("ひ"))
        self.assertTrue(is_word_char("한"))


class SimplePunctuationTest(unittest.TestCase):
    def test_comma(self):
        text, stats = normalize_text("材料齐全,内容完整")
        self.assertEqual(text, "材料齐全，内容完整")
        self.assertEqual(stats["simple"], 1)

    def test_semicolon(self):
        text, stats = normalize_text("第一步;第二步;第三步")
        self.assertEqual(text, "第一步；第二步；第三步")
        # 2 个英文分号
        self.assertEqual(stats["simple"], 2)

    def test_exclaim_question(self):
        text, _ = normalize_text("这是什么!真的吗?")
        self.assertEqual(text, "这是什么！真的吗？")

    def test_parentheses(self):
        text, _ = normalize_text("详见(图1-1)说明(见附录)")
        self.assertEqual(text, "详见（图1-1）说明（见附录）")

    def test_no_english_punct_unchanged(self):
        text, stats = normalize_text("已经是中文标点，不需要替换。")
        self.assertEqual(text, "已经是中文标点，不需要替换。")
        self.assertEqual(stats["simple"], 0)


class AngleBracketTest(unittest.TestCase):
    def test_book_title(self):
        # 实际正文里出现 <> 比较少，主要用于书名号
        text, stats = normalize_text("参见<系统设计说明书>")
        self.assertEqual(text, "参见《系统设计说明书》")
        self.assertEqual(stats["angle"], 2)


class DoubleQuoteTest(unittest.TestCase):
    def test_paired_quotes(self):
        # 英文 "word" -> 中文 "word"
        text, stats = normalize_text('他说:"这是新功能"')
        # 冒号已加入 SIMPLE_PAIRS，替换为中文：
        self.assertEqual(
            text,
            f'他说：{DOUBLE_QUOTE_LEFT}这是新功能{DOUBLE_QUOTE_RIGHT}',
        )
        self.assertEqual(stats["double_quote"], 2)

    def test_multiple_paired(self):
        text, _ = normalize_text('"红色"和"蓝色"')
        self.assertEqual(
            text,
            f'{DOUBLE_QUOTE_LEFT}红色{DOUBLE_QUOTE_RIGHT}和{DOUBLE_QUOTE_LEFT}蓝色{DOUBLE_QUOTE_RIGHT}',
        )

    def test_no_quote_unchanged(self):
        text, stats = normalize_text("他说新功能已完成")
        self.assertEqual(text, "他说新功能已完成")
        self.assertEqual(stats["double_quote"], 0)


class SingleQuoteTest(unittest.TestCase):
    def test_paired_apostrophe(self):
        text, stats = normalize_text("他说:'已完成'")
        # 冒号也替换为中文
        self.assertEqual(
            text,
            f"他说：{SINGLE_QUOTE_LEFT}已完成{SINGLE_QUOTE_RIGHT}",
        )
        self.assertEqual(stats["single_quote"], 2)

    def test_apostrophe_in_word(self):
        # 包含两个单引号：一个开引号、一个闭引号
        text, stats = normalize_text("'hello' world")
        # 'hello' 应配对为 中文引号
        self.assertIn(SINGLE_QUOTE_LEFT, text)
        self.assertIn(SINGLE_QUOTE_RIGHT, text)
        self.assertEqual(stats["single_quote"], 2)

    def test_colon_replaced(self):
        # 冒号在中文正文里应替换
        text, stats = normalize_text("步骤:检查文件")
        self.assertEqual(text, "步骤：检查文件")
        self.assertGreaterEqual(stats["simple"], 1)

    def test_dot_not_replaced(self):
        # 句号不在 SIMPLE_PAIRS 中，避免破坏 1.2.3 / file.txt
        text, stats = normalize_text("版本1.2.3已发布.")
        # 1.2.3 是版本号被白名单保护
        self.assertIn("1.2.3", text)
        # 末尾的 . 不会被替换
        self.assertIn(".", text)
        self.assertNotIn("。", text)


class WhitelistTest(unittest.TestCase):
    def test_url_protected(self):
        # URL 后跟英文逗号+中文，逗号应被替换
        text, stats = normalize_text("详见https://example.com/path,继续访问")
        # URL 整体被白名单保护
        self.assertIn("https://example.com/path", text)
        # URL 后的逗号会被替换为中文
        self.assertIn("，继续访问", text)

    def test_file_path_protected(self):
        text, stats = normalize_text("文件位于C:\\Users\\test\\file.txt,注意备份")
        # 路径里的 \\ 应保留
        self.assertIn("C:\\Users\\test\\file.txt", text)
        # 路径后的逗号仍被替换
        self.assertIn("，注意备份", text)

    def test_markdown_code_fence_protected(self):
        text, _ = normalize_text("示例:\n```\nfoo(a, b)\n```\n结束.")
        # 代码块整体被保护（包括括号、逗号）
        self.assertIn("```\nfoo(a, b)\n```", text)
        # 代码块外的冒号和句号被替换
        self.assertIn("示例：", text)

    def test_inline_code_protected(self):
        text, _ = normalize_text("调用`foo(a, b)`方法")
        self.assertIn("`foo(a, b)`", text)

    def test_caption_label_protected(self):
        text, _ = normalize_text("如图1.1-1所示,这是流程图")
        # 图 1.1-1 中的点不应被替换
        self.assertIn("图1.1-1", text)
        # 标点符号在 caption 之外会被替换
        self.assertIn("，", text)

    def test_caption_with_space(self):
        text, _ = normalize_text("图 1.1-1: 系统架构图")
        # 图 1.1-1 整体被白名单保护（点号在内）
        self.assertIn("图 1.1-1", text)

    def test_decimal_number_protected(self):
        text, _ = normalize_text("系统响应时间为1.5秒,处理精度达99.9%")
        # 数字中的小数点不被替换
        self.assertIn("1.5秒", text)
        self.assertIn("99.9%", text)
        # 中文的逗号替换了英文的逗号
        self.assertIn("，", text)

    def test_abbreviation_protected(self):
        text, _ = normalize_text("支持多种格式,e.g. PDF和Word.")
        # e.g. 整体被保护
        self.assertIn("e.g.", text)

    def test_email_protected(self):
        text, _ = normalize_text("联系support@example.com获取帮助")
        self.assertIn("support@example.com", text)

    def test_heading_number_protected(self):
        text, _ = normalize_text("1. 系统概述\n2. 需求分析")
        # 行首编号 1. 2. 不应被替换
        self.assertIn("1. 系统概述", text)
        self.assertIn("2. 需求分析", text)

    def test_subheading_number_protected(self):
        text, _ = normalize_text("1.1 子章节,1.1.1 子子章节")
        self.assertIn("1.1 子章节", text)
        self.assertIn("1.1.1 子子章节", text)


class MixedTest(unittest.TestCase):
    def test_real_proposal_paragraph(self):
        original = (
            '系统在收到用户上传的材料后(支持PDF,Word格式),'
            '首先进行格式校验,然后调用"智能解析"模块,'
            '输出结果详见图1.1-1'
        )
        text, stats = normalize_text(original)
        # 括号被替换
        self.assertIn("（", text)
        self.assertIn("）", text)
        # 引号配对
        self.assertIn(f"{DOUBLE_QUOTE_LEFT}智能解析{DOUBLE_QUOTE_RIGHT}", text)
        # caption 保护
        self.assertIn("图1.1-1", text)
        # 统计
        self.assertGreater(stats["simple"], 0)
        self.assertEqual(stats["double_quote"], 2)


class DocxRoundTripTest(unittest.TestCase):
    """Build a minimal valid DOCX in memory, normalize, verify."""

    CONTENT_TYPES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="xml" ContentType="application/xml"/>
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>
"""

    ROOT_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>
"""

    def _build_minimal_docx(self, body_text: str) -> bytes:
        document_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    <w:p>
      <w:r>
        <w:t xml:space="preserve">{body_text}</w:t>
      </w:r>
    </w:p>
  </w:body>
</w:document>
"""
        import io
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("[Content_Types].xml", self.CONTENT_TYPES)
            zf.writestr("_rels/.rels", self.ROOT_RELS)
            zf.writestr("word/document.xml", document_xml)
        return buf.getvalue()

    def test_simple_text_replaced(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "in.docx"
            dst = tmp_path / "out.docx"
            src.write_bytes(self._build_minimal_docx("材料齐全,内容完整"))

            stats = normalize_docx(src, dst)
            self.assertTrue(dst.exists())
            self.assertGreater(stats["simple"], 0)

            # Verify output contains Chinese comma
            with zipfile.ZipFile(dst) as zf:
                doc_xml = zf.read("word/document.xml").decode("utf-8")
            self.assertIn("材料齐全，内容完整", doc_xml)
            # The original "材料齐全,内容完整" should no longer appear
            self.assertNotIn("材料齐全,内容完整", doc_xml)

    def test_paired_quotes_in_docx(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "in.docx"
            dst = tmp_path / "out.docx"
            src.write_bytes(
                self._build_minimal_docx('系统输出"智能解析"结果')
            )

            normalize_docx(src, dst)
            with zipfile.ZipFile(dst) as zf:
                doc_xml = zf.read("word/document.xml").decode("utf-8")
            self.assertIn(
                f"系统输出{DOUBLE_QUOTE_LEFT}智能解析{DOUBLE_QUOTE_RIGHT}结果",
                doc_xml,
            )

    def test_caption_protected_in_docx(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "in.docx"
            dst = tmp_path / "out.docx"
            src.write_bytes(
                self._build_minimal_docx("图1.1-1:系统架构图")
            )

            normalize_docx(src, dst)
            with zipfile.ZipFile(dst) as zf:
                doc_xml = zf.read("word/document.xml").decode("utf-8")
            # 冒号被替换
            self.assertIn("图1.1-1：", doc_xml)
            # caption 编号本身保留
            self.assertIn("图1.1-1", doc_xml)

    def test_xml_declaration_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "in.docx"
            dst = tmp_path / "out.docx"
            src.write_bytes(self._build_minimal_docx("测试,内容"))

            normalize_docx(src, dst)
            with zipfile.ZipFile(dst) as zf:
                doc_xml = zf.read("word/document.xml").decode("utf-8")
            self.assertTrue(doc_xml.startswith("<?xml"))
            self.assertIn('encoding="UTF-8"', doc_xml)

    def test_settings_xml_skipped(self):
        """settings.xml should not be modified even if it contains 'text'."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "in.docx"
            dst = tmp_path / "out.docx"

            settings_xml = (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<w:settings xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                '<w:zoom w:percent="100"/>'
                '</w:settings>'
            )
            document_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    <w:p><w:r><w:t>材料,清单</w:t></w:r></w:p>
  </w:body>
</w:document>
"""
            src.write_bytes(b"")
            with zipfile.ZipFile(src, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.writestr("[Content_Types].xml", self.CONTENT_TYPES)
                zf.writestr("_rels/.rels", self.ROOT_RELS)
                zf.writestr("word/document.xml", document_xml)
                zf.writestr("word/settings.xml", settings_xml)

            normalize_docx(src, dst)
            with zipfile.ZipFile(dst) as zf:
                settings_out = zf.read("word/settings.xml").decode("utf-8")
            # settings.xml 未被替换
            self.assertEqual(settings_out, settings_xml)


class PlainFileTest(unittest.TestCase):
    def test_markdown_file_normalized(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "doc.md"
            dst = tmp_path / "out.md"
            src.write_text(
                "# 标题\n\n材料齐全,内容完整. 详见图1.1-1.",
                encoding="utf-8",
            )

            stats = normalize_plain_file(src, dst)
            self.assertTrue(dst.exists())
            result = dst.read_text(encoding="utf-8")
            self.assertIn("材料齐全，内容完整", result)
            self.assertIn("图1.1-1", result)
            self.assertGreater(stats["simple"], 0)

    def test_html_file_normalized(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "doc.html"
            dst = tmp_path / "out.html"
            src.write_text(
                "<p>系统输出\"智能解析\"结果,处理时间1.5秒</p>",
                encoding="utf-8",
            )

            normalize_plain_file(src, dst)
            result = dst.read_text(encoding="utf-8")
            # 逗号被替换
            self.assertIn("，", result)
            # 引号配对
            self.assertIn(f"{DOUBLE_QUOTE_LEFT}智能解析{DOUBLE_QUOTE_RIGHT}", result)
            # 1.5 是 decimal，被保护
            self.assertIn("1.5秒", result)


if __name__ == "__main__":
    unittest.main()
