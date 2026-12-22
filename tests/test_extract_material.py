"""Unit tests for skills/ossd-framework-distiller/scripts/extract_material.py (stdlib unittest)."""

from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest

SCRIPT_DIR = Path(__file__).resolve().parent.parent / "skills" / "ossd-framework-distiller" / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import extract_material as em  # noqa: E402


class TestTextCleaning(unittest.TestCase):
    def test_clean_text_removes_noise_and_normalizes_ligatures(self) -> None:
        raw = (
            "Skip to main content\n"
            "Page 1 of 10\n"
            "De\ufb01nition of \ufb02ux\u00a0with\u00ad soft hyphen\n\n\n\n"
            "© 2026 Queen's Printer for Ontario\n"
            "2 / 10\n"
            "All rights reserved.\n"
            "Second line\n"
        )
        cleaned = em.clean_text(raw)
        self.assertEqual(cleaned, "Definition of flux with soft hyphen\n\nSecond line")

    def test_clean_text_supports_custom_strip_pattern(self) -> None:
        raw = "Custom School Banner\nReal lesson content\n"
        cleaned = em.clean_text(raw, extra_patterns=[re.compile(r"Custom School Banner")])
        self.assertEqual(cleaned, "Real lesson content")

    def test_remove_repeated_chrome_strips_common_headers(self) -> None:
        header = "MHF4U - Unit 2 Rational Functions | Ontario Virtual School"
        pages = [
            f"{header}\nUnique content page 1",
            f"{header}\nUnique content page 2",
            f"{header}\nUnique content page 3",
            f"{header}\nUnique content page 4",
            "Different page 5 without banner",
        ]
        cleaned, removed = em.remove_repeated_chrome(pages)
        self.assertEqual(removed, 4)
        for p in cleaned[:4]:
            self.assertNotIn(header, p)
        self.assertIn("Unique content page 1", cleaned[0])
        self.assertIn("Different page 5 without banner", cleaned[4])


class TestFileExtractors(unittest.TestCase):
    def test_extract_html_preserves_structure_and_markdown_table(self) -> None:
        sample_html = """<!doctype html>
        <html>
          <head><title>Lesson</title><style>.x { color: red; }</style></head>
          <body>
            <nav><a href="#">Home</a><a href="#">Grades</a></nav>
            <h1>Unit 1: Functions</h1>
            <p>Core idea &amp; scope.</p>
            <ul><li>Domain</li><li>Range</li></ul>
            <table>
              <tr><th>Category</th><th>Focus</th></tr>
              <tr><td>K</td><td>Definitions</td></tr>
            </table>
            <footer>Copyright D2L</footer>
            <script>console.log("ignore me");</script>
          </body>
        </html>"""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "lesson.html"
            p.write_text(sample_html, encoding="utf-8")
            md, warnings = em.extract_file(p)
        self.assertEqual(warnings, [])
        self.assertIn("# Unit 1: Functions", md)
        self.assertIn("Core idea & scope.", md)
        self.assertIn("- Domain", md)
        self.assertIn("| Category | Focus |", md)
        self.assertIn("| --- | --- |", md)
        self.assertIn("| K | Definitions |", md)
        self.assertNotIn("console.log", md)
        self.assertNotIn("Grades", md)
        self.assertNotIn("Copyright D2L", md)

    def test_extract_docx_preserves_order_headings_bullets_and_tables(self) -> None:
        import docx

        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "brief.docx"
            doc = docx.Document()
            doc.add_heading("Assignment Brief", level=1)
            doc.add_paragraph("Intro paragraph before rubric.")
            doc.add_paragraph("Required citation style", style="List Bullet")
            table = doc.add_table(rows=2, cols=2)
            table.cell(0, 0).text = "Criteria"
            table.cell(0, 1).text = "Level 4"
            table.cell(1, 0).text = "Thinking"
            table.cell(1, 1).text = "Thorough analysis"
            doc.add_paragraph("Submission notes after rubric.")
            doc.save(str(p))

            md, _ = em.extract_file(p)

        idx_intro = md.index("Intro paragraph before rubric.")
        idx_table = md.index("| Criteria | Level 4 |")
        idx_after = md.index("Submission notes after rubric.")
        self.assertIn("# Assignment Brief", md)
        self.assertIn("- Required citation style", md)
        self.assertIn("| --- | --- |", md)
        self.assertLess(idx_intro, idx_table)
        self.assertLess(idx_table, idx_after)

    def test_extract_pptx_reads_grouped_shapes_and_notes(self) -> None:
        from pptx import Presentation
        from pptx.util import Inches

        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "slides.pptx"
            prs = Presentation()
            slide = prs.slides.add_slide(prs.slide_layouts[6])
            tb = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(1))
            tb.text_frame.text = "Main slide title"
            group = slide.shapes.add_group_shape()
            gtb = group.shapes.add_textbox(Inches(1), Inches(2), Inches(3), Inches(1))
            gtb.text_frame.text = "Grouped diagram label"
            notes = slide.notes_slide.notes_text_frame
            notes.text = "Teacher exam hint: know boundary condition."
            prs.save(str(p))

            md_with_notes, _ = em.extract_file(p, include_notes=True)
            md_no_notes, _ = em.extract_file(p, include_notes=False)

        self.assertIn("Main slide title", md_with_notes)
        self.assertIn("Grouped diagram label", md_with_notes)
        self.assertIn("[Speaker Notes]", md_with_notes)
        self.assertIn("Teacher exam hint", md_with_notes)
        self.assertNotIn("Teacher exam hint", md_no_notes)

    def test_extract_blank_pdf_triggers_ocr_warning_and_fail_flag(self) -> None:
        from pypdf import PdfWriter

        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "scan.pdf"
            writer = PdfWriter()
            writer.add_blank_page(width=200, height=200)
            with p.open("wb") as fh:
                writer.write(fh)

            out_buf, err_buf = io.StringIO(), io.StringIO()
            with redirect_stdout(out_buf), redirect_stderr(err_buf):
                rc = em.main([str(p), "--fail-on-warning"])
            self.assertEqual(rc, 2)
            self.assertIn("扫描版", err_buf.getvalue())

    def test_cli_json_and_strip_pattern(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "notes.txt"
            p.write_text("WATERMARK 2026\nActual physics formula F = ma\n", encoding="utf-8")
            out_buf = io.StringIO()
            with redirect_stdout(out_buf):
                rc = em.main([str(p), "--json", "--strip-pattern", r"WATERMARK\s+\d{4}"])
            self.assertEqual(rc, 0)
            payload = json.loads(out_buf.getvalue())
            self.assertEqual(payload["file_count"], 1)
            self.assertNotIn("WATERMARK", payload["files"][0]["content"])
            self.assertIn("F = ma", payload["files"][0]["content"])
            self.assertEqual(len(payload["files"][0]["sha256_prefix"]), 16)

    def test_cli_multi_file_stats_and_max_chars(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            f1 = tmp_path / "notes.md"
            f2 = tmp_path / "rubric.txt"
            out = tmp_path / "nested" / "cleaned.md"
            f1.write_text("# Unit 1\n\nContent Δ → ∞\n", encoding="utf-8")
            f2.write_text("Level 4: thorough understanding.\n", encoding="utf-8")

            stdout_buf, stderr_buf = io.StringIO(), io.StringIO()
            with redirect_stdout(stdout_buf), redirect_stderr(stderr_buf):
                rc = em.main([str(f1), str(f2), "-o", str(out), "--stats", "--max-chars", "80"])

            self.assertEqual(rc, 0)
            self.assertTrue(out.exists())
            saved = out.read_text(encoding="utf-8")
            self.assertIn("[截断提示]", saved)
            self.assertIn("[stats] 文件数: 2", stderr_buf.getvalue())

    def test_cli_missing_file_returns_nonzero(self) -> None:
        stderr_buf = io.StringIO()
        with redirect_stderr(stderr_buf):
            rc = em.main(["/nonexistent/path/file.pdf"])
        self.assertEqual(rc, 1)
        self.assertIn("错误", stderr_buf.getvalue())


if __name__ == "__main__":
    unittest.main()
