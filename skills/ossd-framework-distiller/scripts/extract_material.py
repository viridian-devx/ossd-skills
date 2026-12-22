#!/usr/bin/env python3
"""
extract_material.py — OSSD 课件文本清洗与提取工具 (Enterprise CLI)

支持从本地 .pdf / .pptx / .docx / .html / .htm / .txt / .md 文件中提取干净的 Markdown 文本，
自动去除多余空行、页码、常见网课平台（Brightspace / D2L / OVS / VHS 等）重复页眉页脚噪音，
保留 DOCX 阅读顺序（段落与 Rubric 表格交错）、Markdown 表格分隔符、列表缩进、
PPTX 组合图形与演讲者备注、HTML 标题/列表/表格结构。

用法:
    python scripts/extract_material.py unit_notes.pdf --stats
    python scripts/extract_material.py notes.pdf rubric.docx -o cleaned.md --stats
    python scripts/extract_material.py notes.pdf --json --strip-pattern "School Watermark"
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from typing import Any, Iterable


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


def _format_markdown_table(rows: list[list[str]]) -> list[str]:
    clean_rows = [r for r in rows if any(c.strip() for c in r)]
    if not clean_rows:
        return []
    width = max(len(r) for r in clean_rows)
    padded = [
        [c.replace("|", "\\|").strip() for c in r] + [""] * (width - len(r))
        for r in clean_rows
    ]
    out = ["| " + " | ".join(padded[0]) + " |"]
    if len(padded) >= 2:
        out.append("| " + " | ".join(["---"] * width) + " |")
        for row in padded[1:]:
            out.append("| " + " | ".join(row) + " |")
    return out


def normalize_text(raw: str) -> str:
    return raw.translate(LIGATURE_MAP).replace("\r\n", "\n").replace("\r", "\n")


def clean_text(raw: str, extra_patterns: list[re.Pattern[str]] | None = None) -> str:
    """去除常见页码、版权页脚、自定义水印正则、无意义空白行并规整连字字符。"""
    patterns = NOISE_PATTERNS + (extra_patterns or [])
    lines: list[str] = []
    for line in normalize_text(raw).split("\n"):
        stripped = re.sub(r"[ \t]+", " ", line).strip()
        if stripped and any(pat.search(stripped) if pat not in NOISE_PATTERNS else pat.match(stripped) for pat in patterns):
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
        self._in_table = False
        self._in_cell = False
        self._table_rows: list[list[str]] = []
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
        elif tag == "table":
            self._in_table = True
            self._table_rows = []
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
                if self._in_table:
                    self._table_rows.append(self._current_row)
                else:
                    self._ensure_newline()
                    self._chunks.append(" | ".join(self._current_row) + "\n")
            self._current_row = []
        elif tag == "table" and self._in_table:
            md_lines = _format_markdown_table(self._table_rows)
            if md_lines:
                self._ensure_blank_line()
                self._chunks.append("\n".join(md_lines) + "\n\n")
            self._table_rows = []
            self._in_table = False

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

    def get_markdown(self, extra_patterns: list[re.Pattern[str]] | None = None) -> str:
        return clean_text("".join(self._chunks), extra_patterns=extra_patterns)


def extract_pdf(path: Path, extra_patterns: list[re.Pattern[str]] | None = None) -> tuple[str, dict[str, Any]]:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError("缺少依赖 pypdf，请运行: pip install pypdf") from exc

    warnings: list[str] = []
    reader = PdfReader(str(path))
    if reader.is_encrypted:
        try:
            decrypted = reader.decrypt("")
        except Exception:
            decrypted = 0
        if not decrypted:
            raise RuntimeError(f"PDF 文件已加密且需要密码: {path.name}，请先解除密码后重试。")

    raw_pages_uncleaned = [page.extract_text() or "" for page in reader.pages]
    raw_chars = sum(len(p) for p in raw_pages_uncleaned)
    raw_pages = [clean_text(p, extra_patterns=extra_patterns) for p in raw_pages_uncleaned]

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
    return "\n\n".join(chunks), {
        "units": len(reader.pages),
        "unit_label": "pages",
        "raw_chars": raw_chars,
        "warnings": warnings,
    }


def _extract_shape_lines(shapes: Iterable[object]) -> list[str]:
    texts: list[str] = []
    for shape in shapes:
        sub_shapes = getattr(shape, "shapes", None)
        if sub_shapes is not None:
            texts.extend(_extract_shape_lines(sub_shapes))
            continue

        if getattr(shape, "has_text_frame", False):
            text = shape.text_frame.text.strip()
            if text:
                texts.append(text)
        if getattr(shape, "has_table", False):
            rows = [[c.text.strip().replace("\n", " ") for c in row.cells] for row in shape.table.rows]
            md_table = _format_markdown_table(rows)
            if md_table:
                texts.append("\n".join(md_table))
    return texts


def extract_pptx(
    path: Path,
    include_notes: bool = True,
    extra_patterns: list[re.Pattern[str]] | None = None,
) -> tuple[str, dict[str, Any]]:
    try:
        from pptx import Presentation
    except ImportError as exc:
        raise RuntimeError("缺少依赖 python-pptx，请运行: pip install python-pptx") from exc

    warnings: list[str] = []
    prs = Presentation(str(path))
    raw_slides_uncleaned: list[str] = []
    raw_slides: list[str] = []

    for slide in prs.slides:
        texts = _extract_shape_lines(slide.shapes)
        if include_notes and getattr(slide, "has_notes_slide", False):
            notes_frame = slide.notes_slide.notes_text_frame
            if notes_frame and notes_frame.text.strip():
                texts.append(f"[Speaker Notes]\n{notes_frame.text.strip()}")
        joined = "\n".join(texts)
        raw_slides_uncleaned.append(joined)
        raw_slides.append(clean_text(joined, extra_patterns=extra_patterns))

    cleaned_slides, removed = remove_repeated_chrome(raw_slides)
    if removed:
        warnings.append(f"已自动过滤 {removed} 行跨页重复幻灯片页眉/页脚")

    chunks = [
        f"## Slide {idx}\n\n{content}"
        for idx, content in enumerate(cleaned_slides, start=1)
        if content
    ]
    return "\n\n".join(chunks), {
        "units": len(prs.slides),
        "unit_label": "slides",
        "raw_chars": sum(len(s) for s in raw_slides_uncleaned),
        "warnings": warnings,
    }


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
    lower = style_name.lower()
    if lower == "title":
        return f"# {text}"
    if "list bullet" in lower:
        return f"- {text}"
    return text


def extract_docx(path: Path, extra_patterns: list[re.Pattern[str]] | None = None) -> tuple[str, dict[str, Any]]:
    try:
        import docx
    except ImportError as exc:
        raise RuntimeError("缺少依赖 python-docx，请运行: pip install python-docx") from exc

    doc = docx.Document(str(path))
    parts: list[str] = []
    raw_chars = 0
    for kind, block in _iter_docx_blocks(doc):
        if kind == "p":
            raw_chars += len(block.text)
            formatted = _format_docx_paragraph(block)
            if formatted:
                parts.append(formatted)
        else:
            rows = [[c.text.strip().replace("\n", " ") for c in row.cells] for row in block.rows]
            raw_chars += sum(len(cell) for row in rows for cell in row)
            md_table = _format_markdown_table(rows)
            if md_table:
                parts.append("\n".join(md_table))
    return clean_text("\n\n".join(parts), extra_patterns=extra_patterns), {
        "units": len(parts),
        "unit_label": "blocks",
        "raw_chars": raw_chars,
        "warnings": [],
    }


def extract_html(path: Path, extra_patterns: list[re.Pattern[str]] | None = None) -> tuple[str, dict[str, Any]]:
    raw = _read_text_with_fallback(path)
    parser = _MarkdownHTMLParser()
    parser.feed(raw)
    parser.close()
    return parser.get_markdown(extra_patterns=extra_patterns), {
        "units": 1,
        "unit_label": "document",
        "raw_chars": len(raw),
        "warnings": [],
    }


def extract_file_with_meta(
    path: Path,
    include_notes: bool = True,
    extra_patterns: list[re.Pattern[str]] | None = None,
) -> dict[str, Any]:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        content, meta = extract_pdf(path, extra_patterns=extra_patterns)
    elif suffix == ".pptx":
        content, meta = extract_pptx(path, include_notes=include_notes, extra_patterns=extra_patterns)
    elif suffix == ".docx":
        content, meta = extract_docx(path, extra_patterns=extra_patterns)
    elif suffix in {".html", ".htm"}:
        content, meta = extract_html(path, extra_patterns=extra_patterns)
    elif suffix in {".txt", ".md"}:
        raw = _read_text_with_fallback(path)
        content = clean_text(raw, extra_patterns=extra_patterns)
        meta = {"units": 1, "unit_label": "document", "raw_chars": len(raw), "warnings": []}
    else:
        raise ValueError(f"暂不支持的文件格式: {suffix}（支持: .pdf / .pptx / .docx / .html / .htm / .txt / .md）")

    raw_chars = int(meta["raw_chars"])
    cleaned_chars = len(content)
    reduction_pct = round(max(0.0, (raw_chars - cleaned_chars) / raw_chars * 100), 1) if raw_chars > 0 else 0.0
    sha256 = hashlib.sha256(path.read_bytes()).hexdigest()[:16]

    return {
        "file": path.name,
        "format": suffix.lstrip("."),
        "sha256_prefix": sha256,
        "units": meta["units"],
        "unit_label": meta["unit_label"],
        "raw_chars": raw_chars,
        "cleaned_chars": cleaned_chars,
        "reduction_pct": reduction_pct,
        "warnings": meta["warnings"],
        "content": content,
    }


def extract_file(
    path: Path,
    include_notes: bool = True,
    extra_patterns: list[re.Pattern[str]] | None = None,
) -> tuple[str, list[str]]:
    """兼容旧版调用签名，返回 (cleaned_markdown, warnings)。"""
    result = extract_file_with_meta(path, include_notes=include_notes, extra_patterns=extra_patterns)
    return result["content"], result["warnings"]


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="提取并清洗 OSSD 课程课件（PDF/PPTX/DOCX/HTML/TXT/MD）为干净 Markdown 或 JSON。"
    )
    parser.add_argument(
        "input_files",
        nargs="+",
        type=Path,
        help="待提取的课件文件路径（支持同时传入多个文件，如讲义 + Rubric）",
    )
    parser.add_argument("-o", "--output", type=Path, help="输出文件路径（默认输出到终端）")
    parser.add_argument("--no-notes", action="store_true", help="提取 PPTX 时忽略演讲者备注（Speaker Notes）")
    parser.add_argument(
        "--strip-pattern",
        action="append",
        default=[],
        help="附加自定义去噪正则（可多次传入，用于移除特定学校页眉水印）",
    )
    parser.add_argument("--json", action="store_true", help="以结构化 JSON 输出提取结果与压缩元数据")
    parser.add_argument("--stats", action="store_true", help="向 stderr 输出提取字符数、去噪比例与告警")
    parser.add_argument("--max-chars", type=int, default=0, help="限制最终输出最大字符数（0 表示不截断）")
    parser.add_argument("--fail-on-warning", action="store_true", help="出现扫描件告警等提示时返回非零退出码 (2)")
    return parser


def main(argv: list[str] | None = None) -> int:
    _configure_utf8_stdio()
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        extra_patterns = [re.compile(p, re.IGNORECASE) for p in args.strip_pattern]
    except re.error as exc:
        print(f"错误: 无效的正则表达式 --strip-pattern: {exc}", file=sys.stderr)
        return 1

    records: list[dict[str, Any]] = []
    all_warnings: list[str] = []

    for input_file in args.input_files:
        if not input_file.exists():
            print(f"错误: 找不到文件 {input_file}", file=sys.stderr)
            return 1
        if not input_file.is_file():
            print(f"错误: 路径不是文件 {input_file}", file=sys.stderr)
            return 1

        try:
            rec = extract_file_with_meta(
                input_file,
                include_notes=not args.no_notes,
                extra_patterns=extra_patterns,
            )
        except Exception as exc:
            print(f"提取失败 ({input_file.name}): {exc}", file=sys.stderr)
            return 1

        records.append(rec)
        all_warnings.extend(rec["warnings"])

    if args.json:
        output_text = json.dumps(
            {
                "file_count": len(records),
                "total_raw_chars": sum(r["raw_chars"] for r in records),
                "total_cleaned_chars": sum(r["cleaned_chars"] for r in records),
                "files": records,
            },
            ensure_ascii=False,
            indent=2,
        ) + "\n"
    else:
        sections = []
        for rec in records:
            body = rec["content"] if rec["content"] else "_(未提取到可见文本)_"
            sections.append(f"# Extracted Material: {rec['file']}\n\n{body}")
        output_text = "\n\n---\n\n".join(sections) + "\n"
        original_len = len(output_text)
        if args.max_chars and args.max_chars > 0 and original_len > args.max_chars:
            output_text = (
                output_text[: args.max_chars].rstrip()
                + f"\n\n> [截断提示] 原文共 {original_len} 字符，已按 --max-chars={args.max_chars} 截取前段。\n"
            )

    for warning in all_warnings:
        print(warning, file=sys.stderr)

    if args.stats:
        total_raw = sum(r["raw_chars"] for r in records)
        total_clean = sum(r["cleaned_chars"] for r in records)
        pct = round(max(0.0, (total_raw - total_clean) / total_raw * 100), 1) if total_raw > 0 else 0.0
        line_count = output_text.count("\n")
        print(
            f"[stats] 文件数: {len(records)} | 原始字符: {total_raw} | 清洗后: {total_clean} (-{pct}%) | 输出行数: {line_count}",
            file=sys.stderr,
        )

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output_text, encoding="utf-8")
        print(f"已输出清洗后的课件文本至: {args.output}", file=sys.stderr)
    else:
        print(output_text, end="")

    if args.fail_on_warning and any(w.startswith("警告:") for w in all_warnings):
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
