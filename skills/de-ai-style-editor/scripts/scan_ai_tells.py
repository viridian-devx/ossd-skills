#!/usr/bin/env python3
"""
scan_ai_tells.py — 中英双语“AI 味用词与结构”客观扫描器 (Enterprise CLI, 零依赖)

用途:
    作为 de-ai-style-editor 的定量定位与复检工具，在改写前后扫描文本中的：
    - 中英文高频模板套词（支持 --rules 挂载团队/课程自定义词表 JSON）
    - 结构信号：二分对比句、元叙事报幕、加粗列表汤、连续重复句首、缓冲语叠甲
    - 节奏与密度：破折号密度、每千单位命中密度、句长变异系数（Burstiness CV）
    - 支持 --compare before.md after.md 直接输出改前/改后指标变化表
    - 支持 --max-tells N 作为文档/PR 质检退出码门禁（超出返回退出码 2）

    注：本脚本仅输出供人工编辑参考的“可解释文本信号”，不提供所谓“AI 检测概率”。

用法:
    python scripts/scan_ai_tells.py draft.md
    python scripts/scan_ai_tells.py a.md b.md --json
    python scripts/scan_ai_tells.py --compare before.md after.md
    python scripts/scan_ai_tells.py draft.md --rules custom.json --max-tells 3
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
    (
        "zh_hedge_stacking",
        re.compile(r"在一定程度上[^。！？\n]{0,10}(?:可能|或许|有望)|(?:或许|可能)会在某种程度"),
    ),
    (
        "en_hedge_stacking",
        re.compile(r"\b(?:may potentially|could possibly|might arguably|to some extent,?\s+it may)\b", re.IGNORECASE),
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


def _load_custom_rules(path: Path | None) -> tuple[list[str], list[str], list[tuple[str, re.Pattern[str]]]]:
    if not path:
        return [], [], []
    data = json.loads(path.read_text(encoding="utf-8"))
    zh_extra = [str(x) for x in data.get("zh_tells", []) if str(x).strip()]
    en_extra = [str(x).lower() for x in data.get("en_tells", []) if str(x).strip()]
    regex_extra: list[tuple[str, re.Pattern[str]]] = []
    for item in data.get("patterns", []):
        name = str(item.get("name", "custom_pattern"))
        expr = str(item.get("regex", ""))
        if expr:
            regex_extra.append((name, re.compile(expr, re.IGNORECASE)))
    return zh_extra, en_extra, regex_extra


def _strip_non_prose_lines(text: str) -> list[tuple[int, str]]:
    """
    保留真实行号的同时屏蔽 YAML frontmatter、围栏代码块、表格分隔线与行内代码/URL，
    降低技术文档与 README 的误报。
    """
    lines = text.replace("\r\n", "\n").replace("\r", "\n").splitlines()
    result: list[tuple[int, str]] = []
    in_fence = False
    in_frontmatter = False

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if idx == 1 and stripped == "---":
            in_frontmatter = True
            continue
        if in_frontmatter:
            if stripped == "---":
                in_frontmatter = False
            continue
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if re.match(r"^\s*\|?(?:\s*:?-{3,}:?\s*\|)+\s*$", line):
            continue
        cleaned = re.sub(r"`[^`]+`", " ", line)
        cleaned = re.sub(r"https?://\S+", " ", cleaned)
        result.append((idx, cleaned))
    return result


def _sentence_units(prose_lines: list[tuple[int, str]]) -> list[str]:
    kept = []
    for _, line in prose_lines:
        if re.match(r"^\s*#{1,6}\s+", line) or re.match(r"^\s*>", line):
            continue
        body = re.sub(r"^\s*[-*]\s+", "", line).strip()
        if body:
            kept.append(body)
    joined = "\n".join(kept)
    return [s.strip() for s in SENT_SPLIT_RE.split(joined) if len(s.strip()) >= 6]


def _measure_sentence_length(sentence: str) -> int:
    return len(ZH_CHAR_RE.findall(sentence)) + len(EN_WORD_RE.findall(sentence))


def _find_bold_bullet_runs(prose_lines: list[tuple[int, str]]) -> list[dict[str, Any]]:
    runs: list[dict[str, Any]] = []
    start = -1
    last_line = -1
    count = 0
    for line_no, line in prose_lines:
        if BOLD_BULLET_RE.match(line):
            if count == 0:
                start = line_no
            count += 1
            last_line = line_no
        else:
            if count >= 3:
                runs.append({"start_line": start, "end_line": last_line, "length": count})
            count = 0
    if count >= 3:
        runs.append({"start_line": start, "end_line": last_line, "length": count})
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


def scan_text(
    text: str,
    custom_rules: tuple[list[str], list[str], list[tuple[str, re.Pattern[str]]]] | None = None,
) -> dict[str, Any]:
    zh_extra, en_extra, regex_extra = custom_rules or ([], [], [])
    zh_terms = tuple(dict.fromkeys([*ZH_TELLS, *zh_extra]))
    en_terms = tuple(dict.fromkeys([*EN_TELLS, *en_extra]))
    patterns = [*STRUCTURAL_PATTERNS, *regex_extra]

    prose_lines = _strip_non_prose_lines(text)
    raw_lines = [(idx, line) for idx, line in enumerate(text.replace("\r\n", "\n").splitlines(), start=1)]
    prose_line_nums = {ln for ln, _ in prose_lines}
    unmasked_prose_lines = [(ln, txt) for ln, txt in raw_lines if ln in prose_line_nums]

    zh_hits: list[dict[str, Any]] = []
    en_hits: list[dict[str, Any]] = []
    zh_counter: Counter[str] = Counter()
    en_counter: Counter[str] = Counter()

    for line_no, line in prose_lines:
        for term in zh_terms:
            found = line.count(term)
            if found:
                zh_counter[term] += found
                zh_hits.append({"term": term, "line": line_no, "count": found})
        lower_line = line.lower()
        for term in en_terms:
            pat = re.compile(r"(?<![a-z])" + re.escape(term) + r"(?![a-z])")
            matches = pat.findall(lower_line)
            if matches:
                en_counter[term] += len(matches)
                en_hits.append({"term": term, "line": line_no, "count": len(matches)})

    structural_hits: list[dict[str, Any]] = []
    for label, pat in patterns:
        for line_no, line in prose_lines:
            for match in pat.finditer(line):
                structural_hits.append(
                    {"pattern": label, "line": line_no, "excerpt": match.group(0).strip()}
                )

    bold_bullet_runs = _find_bold_bullet_runs(unmasked_prose_lines)
    prose_joined = "\n".join(line for _, line in prose_lines)
    em_dash_count = len(re.findall(r"——|—", prose_joined))
    sentences = _sentence_units(prose_lines)
    lengths = [_measure_sentence_length(s) for s in sentences]
    total_units = sum(lengths)
    denom = max(1, total_units)

    mean_len = total_units / len(lengths) if lengths else 0.0
    if len(lengths) >= 2 and mean_len > 0:
        variance = sum((x - mean_len) ** 2 for x in lengths) / len(lengths)
        cv = math.sqrt(variance) / mean_len
    else:
        cv = None

    repeated_openers = _find_repeated_openers(sentences)
    total_lexical = sum(zh_counter.values()) + sum(en_counter.values())
    total_structural = len(structural_hits) + len(bold_bullet_runs) + len(repeated_openers)
    total_tells = total_lexical + total_structural

    return {
        "stats": {
            "lines": len(raw_lines),
            "sentences": len(sentences),
            "units_zh_chars_plus_en_words": total_units,
            "mean_sentence_length": round(mean_len, 2),
            "sentence_length_cv": round(cv, 3) if cv is not None else None,
            "uniform_rhythm_flag": cv is not None and len(lengths) >= 5 and cv < 0.35,
            "em_dash_count": em_dash_count,
            "em_dash_per_1k_units": round(em_dash_count / denom * 1000, 2),
            "lexical_tell_count": total_lexical,
            "lexical_per_1k_units": round(total_lexical / denom * 1000, 2),
            "structural_tell_count": total_structural,
            "structural_per_1k_units": round(total_structural / denom * 1000, 2),
            "total_tell_count": total_tells,
        },
        "zh_lexical_top": zh_counter.most_common(15),
        "en_lexical_top": en_counter.most_common(15),
        "zh_lexical_hits": zh_hits,
        "en_lexical_hits": en_hits,
        "structural_hits": structural_hits,
        "bold_bullet_runs": bold_bullet_runs,
        "repeated_openers": repeated_openers,
    }


def compare_reports(before: dict[str, Any], after: dict[str, Any], before_label: str, after_label: str) -> dict[str, Any]:
    bs, as_ = before["stats"], after["stats"]

    def _delta(key: str) -> float | int | None:
        bv, av = bs[key], as_[key]
        if bv is None or av is None:
            return None
        return round(av - bv, 3) if isinstance(bv, float) or isinstance(av, float) else av - bv

    return {
        "before_label": before_label,
        "after_label": after_label,
        "before": bs,
        "after": as_,
        "deltas": {
            "lexical_tell_count": _delta("lexical_tell_count"),
            "structural_tell_count": _delta("structural_tell_count"),
            "total_tell_count": _delta("total_tell_count"),
            "em_dash_count": _delta("em_dash_count"),
            "em_dash_per_1k_units": _delta("em_dash_per_1k_units"),
            "sentence_length_cv": _delta("sentence_length_cv"),
            "units_zh_chars_plus_en_words": _delta("units_zh_chars_plus_en_words"),
        },
    }


def format_compare_markdown(comp: dict[str, Any]) -> str:
    b, a, d = comp["before"], comp["after"], comp["deltas"]

    def _fmt(v: Any) -> str:
        if v is None:
            return "—"
        if isinstance(v, float) and v > 0:
            return f"+{v}"
        if isinstance(v, int) and v > 0:
            return f"+{v}"
        return str(v)

    lines = [
        f"## AI-Tell Before/After Comparison",
        f"> Before: `{comp['before_label']}` ｜ After: `{comp['after_label']}`",
        "",
        "| 指标 | 改前 | 改后 | 变化 |",
        "| :--- | ---: | ---: | ---: |",
        f"| 词法套词命中 | {b['lexical_tell_count']} | {a['lexical_tell_count']} | {_fmt(d['lexical_tell_count'])} |",
        f"| 结构信号命中 | {b['structural_tell_count']} | {a['structural_tell_count']} | {_fmt(d['structural_tell_count'])} |",
        f"| 总信号数 | {b['total_tell_count']} | {a['total_tell_count']} | {_fmt(d['total_tell_count'])} |",
        f"| 破折号次数 | {b['em_dash_count']} | {a['em_dash_count']} | {_fmt(d['em_dash_count'])} |",
        f"| 破折号 / 1k units | {b['em_dash_per_1k_units']} | {a['em_dash_per_1k_units']} | {_fmt(d['em_dash_per_1k_units'])} |",
        f"| 句长变异系数 (CV) | {b['sentence_length_cv']} | {a['sentence_length_cv']} | {_fmt(d['sentence_length_cv'])} |",
        f"| 篇幅 (字+词) | {b['units_zh_chars_plus_en_words']} | {a['units_zh_chars_plus_en_words']} | {_fmt(d['units_zh_chars_plus_en_words'])} |",
    ]
    return "\n".join(lines) + "\n"


def format_markdown(report: dict[str, Any], label: str) -> str:
    s = report["stats"]
    lines = [
        f"## AI-Tell Scan Report: {label}",
        "",
        "> 提示：以下仅是供人工编辑参考的“用词与结构信号”，不是 AI 检测概率。",
        "",
        "### 核心指标",
        f"- 句数：`{s['sentences']}` ｜ 篇幅：`{s['units_zh_chars_plus_en_words']}` units ｜ 平均句长：`{s['mean_sentence_length']}` ｜ CV：`{s['sentence_length_cv']}`"
        + (" **`[节奏偏均匀]`**" if s["uniform_rhythm_flag"] else ""),
        f"- 词法套词：`{s['lexical_tell_count']}`（`{s['lexical_per_1k_units']}` / 1k）｜ 结构信号：`{s['structural_tell_count']}`（`{s['structural_per_1k_units']}` / 1k）",
        f"- 破折号（`—`/`——`）：`{s['em_dash_count']}` 次（`{s['em_dash_per_1k_units']}` / 1k）",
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

    if s["total_tell_count"] == 0 and not s["uniform_rhythm_flag"]:
        lines.extend(["", "### 结论\n- 未发现明显的模板套词或机械结构信号。"])

    return "\n".join(lines) + "\n"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="扫描中英文草稿中的 AI 味用词与结构信号（零依赖）。")
    parser.add_argument("sources", nargs="+", help="待扫描的文件路径（支持多文件），或 '-' 从标准输入读取")
    parser.add_argument("--compare", action="store_true", help="比较恰好 2 个文件（改前 vs 改后）并输出指标变化")
    parser.add_argument("--rules", type=Path, help="自定义 JSON 词表/正则扩展规则文件")
    parser.add_argument("--json", action="store_true", help="输出 JSON 格式报告")
    parser.add_argument("--max-tells", type=int, default=-1, help="质检门禁：总命中数超过阈值时返回退出码 2")
    return parser


def main(argv: list[str] | None = None) -> int:
    _configure_utf8_stdio()
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        custom_rules = _load_custom_rules(args.rules)
    except Exception as exc:
        print(f"错误: 读取 --rules 失败: {exc}", file=sys.stderr)
        return 1

    if args.compare:
        if len(args.sources) != 2:
            print("错误: --compare 模式需要恰好 2 个输入路径（改前文件 改后文件）。", file=sys.stderr)
            return 1
        try:
            before = scan_text(_read_text(args.sources[0]), custom_rules=custom_rules)
            after = scan_text(_read_text(args.sources[1]), custom_rules=custom_rules)
        except Exception as exc:
            print(f"错误: {exc}", file=sys.stderr)
            return 1
        comp = compare_reports(before, after, args.sources[0], args.sources[1])
        if args.json:
            print(json.dumps(comp, ensure_ascii=False, indent=2))
        else:
            print(format_compare_markdown(comp), end="")
        if args.max_tells >= 0 and after["stats"]["total_tell_count"] > args.max_tells:
            return 2
        return 0

    reports: list[tuple[str, dict[str, Any]]] = []
    for src in args.sources:
        try:
            reports.append((src, scan_text(_read_text(src), custom_rules=custom_rules)))
        except Exception as exc:
            print(f"错误: {exc}", file=sys.stderr)
            return 1

    if args.json:
        payload: Any = (
            reports[0][1]
            if len(reports) == 1
            else {"file_count": len(reports), "reports": [{"source": s, **r} for s, r in reports]}
        )
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print("\n---\n\n".join(format_markdown(r, s) for s, r in reports), end="")

    if args.max_tells >= 0 and any(r["stats"]["total_tell_count"] > args.max_tells for _, r in reports):
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
