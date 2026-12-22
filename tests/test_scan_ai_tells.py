"""Unit tests for skills/de-ai-style-editor/scripts/scan_ai_tells.py."""

from __future__ import annotations

from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

SCRIPT_DIR = Path(__file__).resolve().parent.parent / "skills" / "de-ai-style-editor" / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import scan_ai_tells as sat  # noqa: E402


class TestScanAiTells(unittest.TestCase):
    def test_detects_chinese_ai_tells_and_structures(self) -> None:
        sample = (
            "在当今快节奏的学习环境中，时间管理至关重要。它不仅仅是工具，更是关键抓手。\n"
            "接下来我们将从三个维度剖析：\n"
            "- **目标拆解**：拆小任务降低阻力。\n"
            "- **专注执行**：赋能深度学习体验。\n"
            "- **定期复盘**：形成管理闭环。\n"
            "在一定程度上可能会带来提升。总而言之，这一点不可否认。\n"
        )
        report = sat.scan_text(sample)
        s = report["stats"]
        self.assertGreaterEqual(s["lexical_tell_count"], 5)
        self.assertGreaterEqual(len(report["bold_bullet_runs"]), 1)
        patterns = {h["pattern"] for h in report["structural_hits"]}
        self.assertIn("zh_binary_contrast", patterns)
        self.assertIn("zh_meta_signposting", patterns)
        self.assertIn("zh_hedge_stacking", patterns)

    def test_detects_english_ai_tells_and_repeated_openers(self) -> None:
        sample = (
            "In today's fast-paced digital landscape, documentation plays a pivotal role. "
            "It is not just a record — it's a testament to meticulous engineering. "
            "The team writes clearly. "
            "The team updates specs. "
            "The team checks edge cases. "
            "Ultimately, we must delve into holistic workflows.\n"
        )
        report = sat.scan_text(sample)
        en_terms = dict(report["en_lexical_top"])
        self.assertIn("pivotal", en_terms)
        self.assertIn("testament", en_terms)
        self.assertIn("delve into", en_terms)
        self.assertIn("holistic", en_terms)
        self.assertTrue(any(r["opener"] == "the" and r["count"] == 3 for r in report["repeated_openers"]))
        self.assertGreaterEqual(report["stats"]["em_dash_count"], 1)

    def test_ignores_frontmatter_code_fences_and_inline_code(self) -> None:
        sample = (
            "---\n"
            "description: Avoid delve into tapestry pivotal\n"
            "---\n"
            "Clean prose referencing `delve` and https://example.com/pivotal .\n"
            "```markdown\n"
            "总而言之，赋能闭环。\n"
            "```\n"
        )
        report = sat.scan_text(sample)
        self.assertEqual(report["stats"]["lexical_tell_count"], 0)

    def test_clean_human_prose_reports_zero_tells(self) -> None:
        sample = (
            "Most students put off essays because the blank page feels huge. "
            "Split it into a 20-minute chunk. "
            "Pick one paragraph, pull two quotes from the book, and write a rough claim before touching the intro. "
            "You can fix the opening last.\n"
        )
        report = sat.scan_text(sample)
        self.assertEqual(report["stats"]["total_tell_count"], 0)
        self.assertFalse(report["stats"]["uniform_rhythm_flag"])

    def test_compare_mode_and_max_tells_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            before = Path(tmp) / "before.md"
            after = Path(tmp) / "after.md"
            before.write_text("值得注意的是，这个方案非常闭环。Moreover, it is seamless.\n", encoding="utf-8")
            after.write_text("This plan removes two manual steps.\n", encoding="utf-8")

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = sat.main(["--compare", str(before), str(after), "--json", "--max-tells", "0"])
            self.assertEqual(rc, 0)
            comp = json.loads(buf.getvalue())
            self.assertLess(comp["deltas"]["total_tell_count"], 0)

            buf2 = io.StringIO()
            with redirect_stdout(buf2):
                rc_fail = sat.main([str(before), "--max-tells", "1"])
            self.assertEqual(rc_fail, 2)

    def test_custom_rules_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            rules = Path(tmp) / "rules.json"
            draft = Path(tmp) / "lab.md"
            rules.write_text(
                json.dumps(
                    {
                        "en_tells": ["human error"],
                        "zh_tells": ["下次细心"],
                        "patterns": [{"name": "todo_marker", "regex": r"\[TODO\]"}],
                    }
                ),
                encoding="utf-8",
            )
            draft.write_text("We had human error [TODO] 下次细心。\n", encoding="utf-8")
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = sat.main([str(draft), "--rules", str(rules), "--json"])
            self.assertEqual(rc, 0)
            parsed = json.loads(buf.getvalue())
            self.assertEqual(parsed["stats"]["lexical_tell_count"], 2)
            self.assertEqual(parsed["stats"]["structural_tell_count"], 1)


if __name__ == "__main__":
    unittest.main()
