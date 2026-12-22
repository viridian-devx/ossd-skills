#!/usr/bin/env python3
"""
extract_material.py — OSSD 课件文本清洗与提取工具

支持从本地 .pdf / .pptx / .docx / .html / .htm / .txt / .md 文件中提取干净的 Markdown 文本，
自动去除多余空行、页码、常见网课平台（Brightspace / D2L / OVS / VHS）重复页眉页脚噪音，
保留 DOCX 阅读顺序（段落与 Rubric 表格交错）、PPTX 组合图形与演讲者备注、HTML 标题/列表/表格结构。

用法:
    python scripts/extract_material.py path/to/unit_notes.pdf
    python scripts/extract_material.py notes.pdf rubric.docx -o cleaned_pack.md --stats
    python scripts/extract_material.py slides.pptx --no-notes -o cleaned_slides.md
"""

from __future__ import annotations

import argparse
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from typing import Iterable


NOISE_PATTERNS = [
    re.compile(r"^\s*page\s+\d+\s*(of\s+\d+)?\s*$", re.IGNORECASE),
    re.compile(r"^\s*\d+\s*/\s*\d+\s*$"),
    re.compile(r"^\s*©.*ontario.*$", re.IGNORECASE),
    re.compile(r"^\s*all rights reserved\.?\s*$", re.IGNORECASE),
    re.compile(r"^\s*printed from (brightspace|d2l|google classroom)\b.*$", re.IGNORECASE),
    re.compile(r"^\s*skip to (main )?content\s*$", re.IGNORECASE),
    re.compile(r"^\s*copyright\s+©?\s*\d{4}.*$", re.IGNORECASE),
]

LIGATURE_MAP = str.maketrans(
    {
        "\ufb00": "ff",
        "\ufb01": "fi",
        "\ufb02": "fl",
        "\ufb03": "ffi",
        "\ufb04": "ffl",
        "\u00a0": " ",
        "\u00ad": "",
        "\u200b": "",
        "\ufeff": "",
    }
)

SKIP_HTML_TAGS = {"script", "style", "noscript", "svg", "nav", "footer", "aside", "header"}
BLOCK_HTML_TAGS = {"p", "div", "section", "article", "blockquote", "pre", "br", "hr"}
HEADING_HTML_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6"}


def _configure_utf8_stdio() -> None:
    """避免 Windows 默认 GBK/cp1252 控制台在输出数学符号或中文时抛出 UnicodeEncodeError。"""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


def _read_text_with_fallback(path: Path) -> str:
    data = path.read_bytes()
    for enc in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def normalize_text(raw: str) -> str:
    return raw.translate(LIGATURE_MAP).replace("\r\n", "\n").replace("\r", "\n")


def clean_text(raw: str) -> str:
    """去除常见页码、版权页脚、无意义空白行并规整连字字符。"""
    lines: list[str] = []
    for line in normalize_text(raw).split("\n"):
        stripped = re.sub(r"[ \t]+", " ", line).strip()
        if stripped and any(pat.match(stripped) for pat in NOISE_PATTERNS):
            continue
        lines.append(stripped)

    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def remove_repeated_chrome(pages: list[str], min_pages: int = 4, ratio: float = 0.6) -> tuple[list[str], int]:
    """
    检测并移除跨多页/多张幻灯片重复出现的页眉页脚噪音（如网课标题栏、课程水印）。
    仅在总页数 >= min_pages 且同一非空短行出现在 >= ratio 比例页面时移除。
    """
    if len(pages) < min_pages:
        return pages, 0

    line_doc_freq: Counter[str] = Counter()
    for page in pages:
        unique_lines = {ln.strip() for ln in page.split("\n") if ln.strip()}
        for ln in unique_lines:
            # 排除可能是正常重复标签的极短行或 Markdown 标题/表格
            if 4 <= len(ln) <= 140 and not ln.startswith(("#", "|", "- ")):
                line_doc_freq[ln] += 1

    threshold = max(min_pages - 1, int(len(pages) * ratio + 0.9999))
    repeated = {ln for ln, count in line_doc_freq.items() if count >= threshold}
    if not repeated:
        return pages, 0

    removed_count = 0
    cleaned_pages: list[str] = []
    for page in pages:
        kept: list[str] = []
        for ln in page.split("\n"):
            if ln.strip() in repeated:
                removed_count += 1
                continue
            kept.append(ln)
        cleaned_pages.append(re.sub(r"\n{3,}", "\n\n", "\n".join(kept)).strip())
    return cleaned_pages, removed_count


class _MarkdownHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._skip_depth = 0
        self._chunks: list[str] = []
        self._in_cell = False
        self._current_row: list[str] = []
        self._current_cell: list[str] = []
        self._list_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        if tag in SKIP_HTML_TAGS:
            self._skip_depth += 1
            return
        if self._skip_depth:
            return

        if tag in HEADING_HTML_TAGS:
            level = int(tag[1])
            self._ensure_blank_line()
            self._chunks.append("#" * level + " ")
        elif tag in {"ul", "ol"}:
            self._list_depth += 1
            self._ensure_newline()
        elif tag == "li":
            self._ensure_newline()
            indent = "  " * max(0, self._list_depth - 1)
            self._chunks.append(f"{indent}- ")
        elif tag == "tr":
            self._current_row = []
        elif tag in {"td", "th"}:
            self._in_cell = True
            self._current_cell = []
        elif tag == "br":
            if self._in_cell:
                self._current_cell.append(" ")
            else:
                self._chunks.append("\n")
        elif tag == "hr":
            self._ensure_blank_line()
            self._chunks.append("---\n\n")
        elif tag in BLOCK_HTML_TAGS:
            self._ensure_newline()

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in SKIP_HTML_TAGS:
            if self._skip_depth > 0:
                self._skip_depth -= 1
            return
        if self._skip_depth:
            return

        if tag in HEADING_HTML_TAGS or tag in BLOCK_HTML_TAGS:
            self._ensure_newline()
            if tag in HEADING_HTML_TAGS or tag == "p":
                self._chunks.append("\n")
        elif tag in {"ul", "ol"}:
            self._list_depth = max(0, self._list_depth - 1)
            self._ensure_newline()
        elif tag in {"td", "th"} and self._in_cell:
            cell_text = re.sub(r"\s+", " ", "".join(self._current_cell)).strip()
            self._current_row.append(cell_text)
            self._current_cell = []
            self._in_cell = False
        elif tag == "tr":
            if any(self._current_row):
                self._ensure_newline()
                self._chunks.append(" | ".join(self._current_row) + "\n")
            self._current_row = []

    def handle_data(self, data: str) -> None:
        if self._skip_depth:
            return
        if self._in_cell:
            self._current_cell.append(data)
        else:
            self._chunks.append(data)

    def _ensure_newline(self) -> None:
        if self._chunks and not self._chunks[-1].endswith("\n"):
            self._chunks.append("\n")

    def _ensure_blank_line(self) -> None:
        if not self._chunks:
            return
        tail = "".join(self._chunks[-2:])
        if tail.endswith("\n\n"):
            return
        if tail.endswith("\n"):
            self._chunks.append("\n")
        else:
            self._chunks.append("\n\n")

    def get_markdown(self) -> str:
        return clean_text("".join(self._chunks))


def extract_pdf(path: Path) -> tuple[str, list[str]]:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError("缺少依赖 pypdf，请运行: pip install pypdf") from exc

    warnings: list[str] = []
    reader = PdfReader(str(path))
    raw_pages: list[str] = []
    for page in reader.pages:
        raw_pages.append(clean_text(page.extract_text() or ""))

    cleaned_pages, removed = remove_repeated_chrome(raw_pages)
    if removed:
        warnings.append(f"已自动过滤 {removed} 行跨页重复页眉/页脚")

    chunks = [
        f"## Page {idx}\n\n{content}"
        for idx, content in enumerate(cleaned_pages, start=1)
        if content
    ]
    total_chars = sum(len(p) for p in cleaned_pages)
    if len(reader.pages) > 0 and total_chars < 30 * len(reader.pages):
        warnings.append(
            f"警告: {path.name} 平均每页可提取文本极少 ({total_chars} 字符 / {len(reader.pages)} 页)，"
            "可能是扫描版或纯图片 PDF，建议先 OCR 或提供清晰截图。"
        )
    return "\n\n".join(chunks), warnings


def _extract_shape_lines(shapes: Iterable[object]) -> list[str]:
    texts: list[str] = []
    for shape in shapes:
        # 递归处理组合图形（GroupShape），防止漏掉示意图里的标注
        sub_shapes = getattr(shape, "shapes", None)
        if sub_shapes is not None:
            texts.extend(_extract_shape_lines(sub_shapes))
            continue

        if getattr(shape, "has_text_frame", False):
            text = shape.text_frame.text.strip()
            if text:
                texts.append(text)
        if getattr(shape, "has_table", False):
            for row in shape.table.rows:
                cells = [c.text.strip().replace("\n", " ") for c in row.cells]
                if any(cells):
                    texts.append(" | ".join(cells))
    return texts


def extract_pptx(path: Path, include_notes: bool = True) -> tuple[str, list[str]]:
    try:
        from pptx import Presentation
    except ImportError as exc:
        raise RuntimeError("缺少依赖 python-pptx，请运行: pip install python-pptx") from exc

    warnings: list[str] = []
    prs = Presentation(str(path))
    raw_slides: list[str] = []

    for slide in prs.slides:
        texts = _extract_shape_lines(slide.shapes)
        if include_notes and getattr(slide, "has_notes_slide", False):
            notes_frame = slide.notes_slide.notes_text_frame
            if notes_frame and notes_frame.text.strip():
                texts.append(f"[Speaker Notes]\n{notes_frame.text.strip()}")
        raw_slides.append(clean_text("\n".join(texts)))

    cleaned_slides, removed = remove_repeated_chrome(raw_slides)
    if removed:
        warnings.append(f"已自动过滤 {removed} 行跨页重复幻灯片页眉/页脚")

    chunks = [
        f"## Slide {idx}\n\n{content}"
        for idx, content in enumerate(cleaned_slides, start=1)
        if content
    ]
    return "\n\n".join(chunks), warnings


def _iter_docx_blocks(doc: object) -> Iterable[tuple[str, object]]:
    """按正文真实顺序遍历段落与表格，确保 Assignment Brief 中的 Rubric 表格不脱离上下文。"""
    from docx.oxml.ns import qn
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    for child in doc.element.body.iterchildren():
        if child.tag == qn("w:p"):
            yield "p", Paragraph(child, doc)
        elif child.tag == qn("w:tbl"):
            yield "tbl", Table(child, doc)


def _format_docx_paragraph(paragraph: object) -> str:
    text = paragraph.text.strip()
    if not text:
        return ""
    style_name = getattr(getattr(paragraph, "style", None), "name", "") or ""
    match = re.match(r"^Heading\s+([1-6])$", style_name, re.IGNORECASE)
    if match:
        return f"{'#' * int(match.group(1))} {text}"
    if style_name.lower() == "title":
        return f"# {text}"
    return text


def extract_docx(path: Path) -> tuple[str, list[str]]:
    try:
        import docx
    except ImportError as exc:
        raise RuntimeError("缺少依赖 python-docx，请运行: pip install python-docx") from exc

    doc = docx.Document(str(path))
    parts: list[str] = []
    for kind, block in _iter_docx_blocks(doc):
        if kind == "p":
            formatted = _format_docx_paragraph(block)
            if formatted:
                parts.append(formatted)
        else:
            table_lines: list[str] = []
            for row in block.rows:
                cells = [c.text.strip().replace("\n", " ") for c in row.cells]
                if any(cells):
                    table_lines.append(" | ".join(cells))
            if table_lines:
                parts.append("\n".join(table_lines))
    return clean_text("\n\n".join(parts)), []


def extract_html(path: Path) -> tuple[str, list[str]]:
    raw = _read_text_with_fallback(path)
    parser = _MarkdownHTMLParser()
    parser.feed(raw)
    parser.close()
    return parser.get_markdown(), []


def extract_file(path: Path, include_notes: bool = True) -> tuple[str, list[str]]:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return extract_pdf(path)
    if suffix == ".pptx":
        return extract_pptx(path, include_notes=include_notes)
    if suffix == ".docx":
        return extract_docx(path)
    if suffix in {".html", ".htm"}:
        return extract_html(path)
    if suffix in {".txt", ".md"}:
        return clean_text(_read_text_with_fallback(path)), []
    raise ValueError(f"暂不支持的文件格式: {suffix}（支持: .pdf / .pptx / .docx / .html / .htm / .txt / .md）")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="提取并清洗 OSSD 课程课件（PDF/PPTX/DOCX/HTML/TXT/MD）为干净 Markdown。"
    )
    parser.add_argument("input_files", nargs="+", type=Path, help="待提取的课件文件路径（支持同时传入多个文件，如讲义 + Rubric）")
    parser.add_argument("-o", "--output", type=Path, help="输出 Markdown 文件路径（默认输出到终端）")
    parser.add_argument("--no-notes", action="store_true", help="提取 PPTX 时忽略演讲者备注（Speaker Notes）")
    parser.add_argument("--stats", action="store_true", help="向 stderr 输出提取字符数、行数与去噪提示")
    parser.add_argument("--max-chars", type=int, default=0, help="限制输出最大字符数（0 表示不截断）")
    return parser


def main(argv: list[str] | None = None) -> int:
    _configure_utf8_stdio()
    parser = _build_parser()
    args = parser.parse_args(argv)

    sections: list[str] = []
    all_warnings: list[str] = []

    for input_file in args.input_files:
        if not input_file.exists():
            print(f"错误: 找不到文件 {input_file}", file=sys.stderr)
            return 1
        if not input_file.is_file():
            print(f"错误: 路径不是文件 {input_file}", file=sys.stderr)
            return 1

        try:
            result, warnings = extract_file(input_file, include_notes=not args.no_notes)
        except Exception as exc:
            print(f"提取失败 ({input_file.name}): {exc}", file=sys.stderr)
            return 1

        all_warnings.extend(warnings)
        header = f"# Extracted Material: {input_file.name}\n\n"
        body = result if result else "_(未提取到可见文本)_"
        sections.append(f"{header}{body}")

    output_text = "\n\n---\n\n".join(sections) + "\n"
    original_len = len(output_text)
    if args.max_chars and args.max_chars > 0 and len(output_text) > args.max_chars:
        output_text = (
            output_text[: args.max_chars].rstrip()
            + f"\n\n> [截断提示] 原文共 {original_len} 字符，已按 --max-chars={args.max_chars} 截取前段。\n"
        )

    for warning in all_warnings:
        print(warning, file=sys.stderr)

    if args.stats:
        line_count = output_text.count("\n")
        print(
            f"[stats] 文件数: {len(args.input_files)} | 输出字符: {len(output_text)} | 输出行数: {line_count}",
            file=sys.stderr,
        )

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output_text, encoding="utf-8")
        print(f"已输出清洗后的课件文本至: {args.output}", file=sys.stderr)
    else:
        print(output_text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
