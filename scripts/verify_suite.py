#!/usr/bin/env python3
"""
verify_suite.py — ossd-skills 套件一键自检脚本

依次执行：
1. 全部 Python 脚本与测试文件的语法编译检查 (py_compile)
2. skills-manifest.json 文件路径与目录一致性校验
3. 全套 unittest 单元测试（包含 frontmatter / 链接 / 跨技能引用 / CLI 功能测试）
"""

from __future__ import annotations

import json
from pathlib import Path
import py_compile
import sys
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent


def check_syntax() -> list[str]:
    errors: list[str] = []
    for py_file in sorted(REPO_ROOT.rglob("*.py")):
        if "__pycache__" in py_file.parts:
            continue
        try:
            py_compile.compile(str(py_file), doraise=True)
        except py_compile.PyCompileError as exc:
            errors.append(f"Syntax error in {py_file.relative_to(REPO_ROOT)}: {exc}")
    return errors


def check_manifest() -> list[str]:
    errors: list[str] = []
    manifest_path = REPO_ROOT / "skills-manifest.json"
    if not manifest_path.exists():
        return ["Missing skills-manifest.json"]
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    listed_names: set[str] = set()
    for skill in manifest.get("skills", []):
        name = skill.get("name", "")
        listed_names.add(name)
        for field in ("entrypoint",):
            rel = skill.get(field, "")
            if not (REPO_ROOT / rel).exists():
                errors.append(f"Manifest {name}: missing {field} -> {rel}")
        for field in ("references", "templates", "examples", "scripts"):
            for rel in skill.get(field, []):
                if not (REPO_ROOT / rel).exists():
                    errors.append(f"Manifest {name}: missing {field} entry -> {rel}")

    disk_names = {p.name for p in (REPO_ROOT / "skills").iterdir() if p.is_dir()}
    if listed_names != disk_names:
        errors.append(
            f"Manifest mismatch: listed={sorted(listed_names)} vs disk={sorted(disk_names)}"
        )
    return errors


def main() -> int:
    print("[1/3] Checking Python syntax...")
    syntax_errors = check_syntax()
    if syntax_errors:
        for e in syntax_errors:
            print(f"  FAIL: {e}", file=sys.stderr)
        return 1
    print("  OK")

    print("[2/3] Checking skills-manifest.json parity...")
    manifest_errors = check_manifest()
    if manifest_errors:
        for e in manifest_errors:
            print(f"  FAIL: {e}", file=sys.stderr)
        return 1
    print("  OK")

    print("[3/3] Running unittest suite...")
    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=str(REPO_ROOT / "tests"), pattern="test_*.py")
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    if not result.wasSuccessful():
        return 1

    print("\nALL SUITE CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
