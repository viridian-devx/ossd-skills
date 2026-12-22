#!/usr/bin/env python3
"""
scan_ai_tells.py — 中英双语“AI 味用词与结构”客观扫描器（零外部依赖）

用途:
    作为 de-ai-style-editor 的辅助定位工具，在改写前后扫描文本中的高频套词、
    二分对比句式、加粗列表汤、破折号密度、开头重复度与句长变异系数（Burstiness CV）。
    注：本脚本只输出“可编辑的文本信号”，不提供所谓“AI 检测概率”。

用法:
    python scripts/scan_ai_tells.py draft.md
    python scripts/scan_ai_tells.py draft.md --json
    cat draft.txt | python scripts/scan_ai_tells.py -
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re
import sys
from typing import Any


ZH_TELLS: tuple[str, ...] = (
    "值得注意的是",
    "不可否认",
    "显而易见",
    "毋庸置疑",
    "总而言之",
    "综上所述",
    "归根结底",
    "换言之",
    "与此同时",
    "更重要的是",
    "在当今快速发展",
    "在当今快节奏",
    "深入剖析",
    "全面解读",
    "全方位",
    "多维度",
    "底层逻辑",
    "赋能",
    "抓手",
    "闭环",
    "生态",
    "行稳致远",
    "至关重要",
    "不可或缺",
    "里程碑式",
    "革命性",
    "行之有效",
    "仿佛在诉说",
    "如同一幅画卷",
    "折射出",
    "赋予了新的生命力",
)

EN_TELLS: tuple[str, ...] = (
    "delve into",
    "delve",
    "tapestry",
    "testament",
    "pivotal",
    "paramount",
    "underscore",
    "multifaceted",
    "nuanced",
    "navigate the complexities",
    "foster a sense of",
    "it is worth noting",
    "it is important to note",
    "in today's fast-paced",
    "in today's rapidly evolving",
    "rapidly evolving",
    "digital landscape",
    "ever-evolving",
    "holistic",
    "seamlessly",
    "seamless",
    "leverage",
    "elevate",
    "streamline",
    "embark",
    "groundbreaking",
    "meticulous",
    "vibrant",
    "synergy",
    "realm",
    "beacon",
    "interplay",
    "serves as a testament",
    "plays a crucial role",
    "plays a pivotal role",
    "in conclusion",
    "ultimately",
    "moreover",
    "furthermore",
    "additionally",
)

STRUCTURAL_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "zh_binary_contrast",
        re.compile(r"不是[^。！？\n]{1,30}而是|不仅[仅]?[^。！？\n]{1,30}更[是]"),
    ),
    (
        "en_binary_contrast",
        re.compile(
            r"\b(?:it is|it's|this is)\s+not\s+(?:just|merely|only)\b[^.!?\n]{1,60}[—–,-]\s*(?:it's|it is|but)\b|\bnot only\b[^.!?\n]{1,60}\bbut also\b",
            re.IGNORECASE,
        ),
    ),
    (
        "zh_meta_signposting",
        re.compile(r"(?:接下来|下面|本文).{0,10}(?:从|围绕).{1,12}(?:个?(?:方面|维度|角度))"),
    ),
    (
        "en_meta_signposting",
        re.compile(r"\b(?:let's break this down|in this section,?\s+we will|let's explore)\b", re.IGNORECASE),
    ),
]

BOLD_BULLET_RE = re.compile(r"^\s*[-*]\s+\*\*[^*]+\*\*\s*[:：]")
ZH_CHAR_RE = re.compile(r"[\u4e00-\u9fff]")
EN_WORD_RE = re.compile(r"[A-Za-z0-9']+")
SENT_SPLIT_RE = re.compile(r"[。！？!?]+|\.(?=\s|$)")
EN_OPENER_RE = re.compile(r"^[A-Za-z]+")
ZH_OPENER_RE = re.compile(r"^[\u4e00-\u9fff]{2}")


def _configure_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


def _read_text(source: str) -> str:
    if source == "-":
        return sys.stdin.read()
    path = Path(source)
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"找不到文件: {source}")
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def _strip_code_fences(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.DOTALL)


def _sentence_units(text: str) -> list[str]:
    clean = re.sub(r"^\s*#.*$", "", text, flags=re.MULTILINE)
    clean = re.sub(r"^\s*[-*]\s+", "", clean, flags=re.MULTILINE)
    return [s.strip() for s in SENT_SPLIT_RE.split(clean) if len(s.strip()) >= 6]


def _measure_sentence_length(sentence: str) -> int:
    zh_chars = len(ZH_CHAR_RE.findall(sentence))
    en_words = len(EN_WORD_RE.findall(sentence))
    return zh_chars + en_words


def _find_bold_bullet_runs(lines: list[str]) -> list[dict[str, Any]]:
    runs: list[dict[str, Any]] = []
    start = -1
    count = 0
    for idx, line in enumerate(lines, start=1):
        if BOLD_BULLET_RE.match(line):
            if count == 0:
                start = idx
            count += 1
        else:
            if count >= 3:
                runs.append({"start_line": start, "end_line": idx - 1, "length": count})
            count = 0
    if count >= 3:
        runs.append({"start_line": start, "end_line": len(lines), "length": count})
    return runs


def _find_repeated_openers(sentences: list[str]) -> list[dict[str, Any]]:
    openers: list[str] = []
    for s in sentences:
        stripped = s.lstrip("\"'“”‘’(")
        m_en = EN_OPENER_RE.match(stripped)
        if m_en:
            openers.append(m_en.group(0).lower())
            continue
        m_zh = ZH_OPENER_RE.match(stripped)
        if m_zh:
            openers.append(m_zh.group(0))
            continue
        openers.append("")

    repeats: list[dict[str, Any]] = []
    streak = 1
    for i in range(1, len(openers)):
        if openers[i] and openers[i] == openers[i - 1]:
            streak += 1
        else:
            if streak >= 3:
                repeats.append({"opener": openers[i - 1], "count": streak})
            streak = 1
    if streak >= 3 and openers:
        repeats.append({"opener": openers[-1], "count": streak})
    return repeats


def scan_text(text: str) -> dict[str, Any]:
    prose = _strip_code_fences(text)
    lines = prose.splitlines()

    zh_hits: list[dict[str, Any]] = []
    en_hits: list[dict[str, Any]] = []
    zh_counter: Counter[str] = Counter()
    en_counter: Counter[str] = Counter()

    for line_no, line in enumerate(lines, start=1):
        for term in ZH_TELLS:
            found = line.count(term)
            if found:
                zh_counter[term] += found
                zh_hits.append({"term": term, "line": line_no, "count": found})
        lower_line = line.lower()
        for term in EN_TELLS:
            pat = re.compile(r"(?<![a-z])" + re.escape(term) + r"(?![a-z])")
            matches = pat.findall(lower_line)
            if matches:
                en_counter[term] += len(matches)
                en_hits.append({"term": term, "line": line_no, "count": len(matches)})

    structural_hits: list[dict[str, Any]] = []
    for label, pat in STRUCTURAL_PATTERNS:
        for line_no, line in enumerate(lines, start=1):
            for match in pat.finditer(line):
                structural_hits.append(
                    {"pattern": label, "line": line_no, "excerpt": match.group(0).strip()}
                )

    bold_bullet_runs = _find_bold_bullet_runs(lines)
    em_dash_count = len(re.findall(r"——|—", prose))
    sentences = _sentence_units(prose)
    lengths = [_measure_sentence_length(s) for s in sentences]
    total_units = max(1, sum(lengths))

    mean_len = sum(lengths) / len(lengths) if lengths else 0.0
    if len(lengths) >= 2 and mean_len > 0:
        variance = sum((x - mean_len) ** 2 for x in lengths) / len(lengths)
        cv = math.sqrt(variance) / mean_len
    else:
        cv = None

    repeated_openers = _find_repeated_openers(sentences)
    total_lexical = sum(zh_counter.values()) + sum(en_counter.values())
    total_structural = len(structural_hits) + len(bold_bullet_runs) + len(repeated_openers)
    em_dash_per_1k = round(em_dash_count / total_units * 1000, 2)

    uniform_warning = cv is not None and len(lengths) >= 5 and cv < 0.35

    return {
        "stats": {
            "lines": len(lines),
            "sentences": len(sentences),
            "units_zh_chars_plus_en_words": sum(lengths),
            "mean_sentence_length": round(mean_len, 2),
            "sentence_length_cv": round(cv, 3) if cv is not None else None,
            "uniform_rhythm_flag": uniform_warning,
            "em_dash_count": em_dash_count,
            "em_dash_per_1k_units": em_dash_per_1k,
            "lexical_tell_count": total_lexical,
            "structural_tell_count": total_structural,
        },
        "zh_lexical_top": zh_counter.most_common(15),
        "en_lexical_top": en_counter.most_common(15),
        "zh_lexical_hits": zh_hits,
        "en_lexical_hits": en_hits,
        "structural_hits": structural_hits,
        "bold_bullet_runs": bold_bullet_runs,
        "repeated_openers": repeated_openers,
    }


def format_markdown(report: dict[str, Any], label: str) -> str:
    s = report["stats"]
    lines = [
        f"## AI-Tell Scan Report: {label}",
        "",
        "> 提示：以下仅是供人工编辑参考的“用词与结构信号”，不是 AI 检测概率。",
        "",
        "### 核心指标",
        f"- 句数：`{s['sentences']}` ｜ 平均句长：`{s['mean_sentence_length']}` ｜ 句长变异系数 (CV)：`{s['sentence_length_cv']}`"
        + (" **`[节奏偏均匀]`**" if s["uniform_rhythm_flag"] else ""),
        f"- 词法套词命中：`{s['lexical_tell_count']}` ｜ 结构信号命中：`{s['structural_tell_count']}`",
        f"- 破折号（`—`/`——`）：`{s['em_dash_count']}` 次（`{s['em_dash_per_1k_units']}` / 1k units）",
    ]

    if report["zh_lexical_top"]:
        items = ", ".join(f"`{t}`×{c}" for t, c in report["zh_lexical_top"])
        lines.extend(["", f"### 中文高频套词\n- {items}"])
    if report["en_lexical_top"]:
        items = ", ".join(f"`{t}`×{c}" for t, c in report["en_lexical_top"])
        lines.extend(["", f"### English High-Frequency Tells\n- {items}"])

    if report["structural_hits"] or report["bold_bullet_runs"] or report["repeated_openers"]:
        lines.extend(["", "### 结构信号"])
        for hit in report["structural_hits"]:
            lines.append(f"- 第 {hit['line']} 行 `{hit['pattern']}`：`{hit['excerpt']}`")
        for run in report["bold_bullet_runs"]:
            lines.append(
                f"- 第 {run['start_line']}–{run['end_line']} 行 `bold_bullet_soup`：连续 {run['length']} 条加粗小标题列表"
            )
        for rep in report["repeated_openers"]:
            lines.append(f"- `repeated_opener`：连续 {rep['count']} 句以 `{rep['opener']}` 开头")

    if s["lexical_tell_count"] == 0 and s["structural_tell_count"] == 0 and not s["uniform_rhythm_flag"]:
        lines.extend(["", "### 结论\n- 未发现明显的模板套词或机械结构信号。"])

    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    _configure_utf8_stdio()
    parser = argparse.ArgumentParser(description="扫描中英文草稿中的 AI 味用词与结构信号（零依赖）。")
    parser.add_argument("source", help="待扫描的文件路径，或使用 '-' 从标准输入读取")
    parser.add_argument("--json", action="store_true", help="输出 JSON 格式报告")
    args = parser.parse_args(argv)

    try:
        text = _read_text(args.source)
    except Exception as exc:
        print(f"错误: {exc}", file=sys.stderr)
        return 1

    report = scan_text(text)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(format_markdown(report, args.source), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
