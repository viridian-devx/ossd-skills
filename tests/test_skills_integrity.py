"""Suite-level integrity checks for all skills under skills/."""

from __future__ import annotations

from pathlib import Path
import re
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"
EXTERNAL_OSSD_NAMES = {"ossd-workbench"}
EXPECTED_SKILLS = {
    "ossd-framework-distiller",
    "ossd-quiz-trap-trainer",
    "ossd-lab-error-analyst",
    "ossd-voice-polisher",
    "ossd-rubric-pregrader",
    "de-ai-style-editor",
}


class TestSkillsIntegrity(unittest.TestCase):
    def setUp(self) -> None:
        self.skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())
        self.skill_names = {p.name for p in self.skill_dirs}

    def test_expected_skills_present(self) -> None:
        self.assertEqual(self.skill_names, EXPECTED_SKILLS)

    def test_frontmatter_valid_for_all_skills(self) -> None:
        for skill_dir in self.skill_dirs:
            skill_md = skill_dir / "SKILL.md"
            with self.subTest(skill=skill_dir.name):
                self.assertTrue(skill_md.exists(), f"Missing SKILL.md in {skill_dir}")
                text = skill_md.read_text(encoding="utf-8")
                match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
                self.assertIsNotNone(match, f"Missing YAML frontmatter in {skill_md}")
                fm = match.group(1)
                name_match = re.search(r"^name:\s*([a-z0-9-]+)\s*$", fm, re.MULTILINE)
                self.assertIsNotNone(name_match, f"Invalid or missing name in {skill_md}")
                self.assertEqual(name_match.group(1), skill_dir.name)
                self.assertIn("description:", fm)
                self.assertGreater(len(fm), 80, f"Description too short in {skill_md}")

    def test_all_relative_markdown_links_resolve(self) -> None:
        md_files = [REPO_ROOT / "README.md", *SKILLS_DIR.rglob("*.md")]
        link_pat = re.compile(r"\]\((\./[^)#]+)\)")
        for md_file in md_files:
            text = md_file.read_text(encoding="utf-8")
            for match in link_pat.finditer(text):
                rel_target = match.group(1)
                target = (md_file.parent / rel_target).resolve()
                with self.subTest(source=str(md_file.relative_to(REPO_ROOT)), link=rel_target):
                    self.assertTrue(target.exists(), f"Broken relative link {rel_target} in {md_file}")

    def test_cross_skill_references_exist(self) -> None:
        ref_pat = re.compile(r"`(ossd-[a-z0-9-]+)`")
        valid_names = self.skill_names | EXTERNAL_OSSD_NAMES
        for skill_md in SKILLS_DIR.rglob("SKILL.md"):
            text = skill_md.read_text(encoding="utf-8")
            for match in ref_pat.finditer(text):
                name = match.group(1)
                with self.subTest(source=skill_md.parent.name, ref=name):
                    self.assertIn(name, valid_names, f"Unknown cross-skill ref {name} in {skill_md}")


if __name__ == "__main__":
    unittest.main()
