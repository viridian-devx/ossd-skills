# ossd-skills

**面向安省高中（OSSD）学习与双语表达质检的 6 技能 Agent Skills 套件**  
*A production-grade, bilingual (EN/ZH) suite of 6 `SKILL.md` Agent Skills built for Ontario Secondary School Diploma coursework, scientific labs, clear writing, and pre-submission QA — backed by zero-dependency CLI tools, a machine-readable manifest, and cross-OS CI.*

[![CI](https://github.com/viridian-devx/ossd-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/viridian-devx/ossd-skills/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Format: SKILL.md](https://img.shields.io/badge/Format-SKILL.md-green.svg)](./skills-manifest.json)
[![Skills: 6](https://img.shields.io/badge/Skills-6-orange.svg)](#skills-deep-dive--各技能详解)
[![Python: 3.10+](https://img.shields.io/badge/Python-3.10+-3776AB.svg)](./requirements.txt)

---

## Why This Suite Exists / 为什么需要这套技能

通用对话模型在面对 OSSD 课程与写作任务时，常有 5 类顽疾：
1. **整段复述/翻译讲义**，不按安省 *Growing Success* 四维评分表（**KTCA / KICA**）重组考点；
2. **凭空编造权重**（动不动默认 `25%/25%/25%/25%`）或塞入虚构的引用、案例与实验数据；
3. **刷题直接剧透答案**，看懂解析以为自己会了，上了英文考卷还是踩边界条件陷阱；
4. **理科报告写空话**（如 `human error`、`be more careful next time`），甚至误差推导方向与实测 `Percent Error` 正负号相反；
5. **润色只会换近义词**，保留了“宏大开头 → 三条加粗列表 → 总结升华”的典型 AI 骨架。

`ossd-skills` 把这 5 个高频痛点拆成 **6 个职责清晰、可独立调用也可串联协作的 `SKILL.md` 技能**，并配套两款可脚本化的命令行工具（`extract_material.py`、`scan_ai_tells.py`）、结构化清单 [`skills-manifest.json`](./skills-manifest.json) 和自动化测试 [`scripts/verify_suite.py`](./scripts/verify_suite.py)。

---

## Workflow & Routing Matrix / 协同流程图与快速选型

```mermaid
flowchart LR
    A["1. ossd-framework-distiller\n课件降噪 · Big Ideas · KTCA/KICA"] --> B["2. ossd-quiz-trap-trainer\n考前挖坑陪练 · 断点诊断 · 变式复测"]
    A --> C["3. ossd-lab-error-analyst\n理科 Lab 变量 · 误差方向 · 有效数字"]
    A --> D["4. ossd-voice-polisher\nOSSD 英文草稿 · 翻译腔 · 语气教学"]
    C --> D
    D --> F["5. de-ai-style-editor\n中英双语 · 去 AI 味结构与用词"]
    C --> E["6. ossd-rubric-pregrader\n提交前 Level 4 预审 · 修改清单"]
    F --> E
    D --> E
```

| 你现在想做什么 | 直接调用哪个 Skill | 一句话差异说明 |
| :--- | :--- | :--- |
| 刚拿到 30 页 PDF / PPT / D2L Reading 或 Rubric，想快速抓拿分主线 | [`ossd-framework-distiller`](#1-ossd-framework-distiller--课程框架逆向提纯器) | 只做降噪、骨架重组、术语表与 Rubric 映射 |
| 马上 Quiz / Unit Test，想做英文易错题并查出思维断点 | [`ossd-quiz-trap-trainer`](#2-ossd-quiz-trap-trainer--考前挖坑变式陪练) | 强制隐藏答案先作答，答完定位断点再出换皮变式 |
| 在写 `SCH/SPH/SBI/SES` 实验报告，卡在变量、误差方向或有效数字 | [`ossd-lab-error-analyst`](#3-ossd-lab-error-analyst--理科-lab-变量与误差诊断器) | 禁用 `human error`，严格核对公式推导与实测正负号 |
| 写好了 OSSD 英文初稿，想改掉中式翻译腔并学会地道表达 | [`ossd-voice-polisher`](#4-ossd-voice-polisher--ossd-英文草稿教练) | 锚定 11–12 年级清晰学术英文，逐句给标签与学习理由 |
| 有一篇中/英文稿件（文章、报告、README、邮件），AI 味和列表腔太重 | [`de-ai-style-editor`](#5-de-ai-style-editor--中英双语去-ai-味编辑) | 两遍编辑：先拆机械骨架，再洗套词；附定量扫描与对比脚本 |
| 作业初稿写完了，提交前想对照 Rubric 模拟打分排雷 | [`ossd-rubric-pregrader`](#6-ossd-rubric-pregrader--提交前-level-4-预审官) | 给四维档位与证据、按收益/耗时排序修改清单、30 秒格式排雷 |

> **KTCA = KICA 全套兼容**：安省各教育局/学校混用 **KTCA**（*Thinking*）与 **KICA**（*Inquiry*），二者指 *Growing Success* 评估表中的同一维度。全套技能统一兼容两种叫法，且**未提供权重时绝不自行假设分值比例**。

---

## Skills Deep Dive / 各技能详解

### 1. `ossd-framework-distiller` — 课程框架逆向提纯器
- **入口**：[`SKILL.md`](./skills/ossd-framework-distiller/SKILL.md) ｜ **示例**：[`mhf4u-sample-output.md`](./skills/ossd-framework-distiller/examples/mhf4u-sample-output.md)
- **参考库**：[`ktca-rubric-guide.md`](./skills/ossd-framework-distiller/references/ktca-rubric-guide.md)（Level 1–4 分水岭 + 11 类 Rubric 动词解码）、[`subject-profiles.md`](./skills/ossd-framework-distiller/references/subject-profiles.md)（数学 / 理科 / 英语与 ESL / 人文社科法学 / 商科金融经济 / 计算机 + 兜底规则）
- **三种自动模式**：
  - `标准 KTCA 模式`（仅有讲义/笔记）
  - `Rubric 逆向映射模式`（讲义 + Rubric，额外输出 4 列 Level 4 映射表）
  - `纯 Rubric 逆向规划模式`（仅给作业要求/Rubric，产出必交产物与执行步骤）
- **配套工具**：[`extract_material.py`](./skills/ossd-framework-distiller/scripts/extract_material.py) 支持 `.pdf` / `.pptx` / `.docx` / `.html` / `.htm` / `.txt` / `.md`，可去页码与多页重复页眉、规整 PDF 连字字符、识别加密/扫描件 PDF、保留 DOCX 段落与 Rubric 表格阅读顺序、提取 PPTX 组合图形与演讲者备注。
- **调用示例**：
  - `用 ossd-framework-distiller 帮我把这份 MHF4U 有理函数 PDF 和 Rubric 提纯成 KTCA 速查卡。`
  - `Distill these BBB4M Unit 3 notes into Big Ideas, KICA points, bilingual terms, and 3 Level 4 checks.`

### 2. `ossd-quiz-trap-trainer` — 考前挖坑变式陪练
- **入口**：[`SKILL.md`](./skills/ossd-quiz-trap-trainer/SKILL.md) ｜ **题型原型库**：[`trap-question-patterns.md`](./skills/ossd-quiz-trap-trainer/references/trap-question-patterns.md)
- **覆盖学科**：`MCR3U/MHF4U/MCV4U/MDM4U`、`SCH/SPH/SBI (3U/4U)`、`ENG4U/HZT4U/HSB4U/CHY4U/CLN4U`、`BBB4M/BOH4M/CIA4U/BAT4M`、`ICS3U/4U`
- **工作流亮点**：
  - 双模式：**考前阶梯陪练**（默认 3 题，可扩至 5 题）与 **错题变式强化**（贴入历史错题，定位后出 2 道换皮题）。
  - **严格防剧透**：出题时只标题号与 KTCA 维度，不写穿陷阱名称；等你答完才出批改总览表。
  - 5 类断点精确归因：`概念混淆` / `审题漏条件` / `推导跳步` / `表达失范` / `迁移失败`，并针对关键错题即时追加 1 道换皮巩固题。
- **调用示例**：
  - `我明天考 SCH4U 化学平衡 Quiz，用 ossd-quiz-trap-trainer 出 3 道英文易错题先考我。`
  - `Here is a MCV4U optimization question I got wrong—diagnose my breakpoint and give me 2 variants.`

### 3. `ossd-lab-error-analyst` — 理科 Lab 变量与误差诊断器
- **入口**：[`SKILL.md`](./skills/ossd-lab-error-analyst/SKILL.md) ｜ **示例**：[`sch4u-calorimetry-error-review.md`](./skills/ossd-lab-error-analyst/examples/sch4u-calorimetry-error-review.md)
- **规范库**：[`science-lab-standards.md`](./skills/ossd-lab-error-analyst/references/science-lab-standards.md)
- **核心能力**：
  - 核查 **IV / DV / CV / Control Group** 与 `If...then...because...` 假设格式；
  - 剔除 `human error`、`miscalculation`、`be more careful` 等低分写法，输出 5 列 **Sources of Error 方向自洽核查表**（明确标出与实测 `Percent Error` 正负号是否矛盾）；
  - 覆盖量热、滴定、产率、气体定律、分光光度计、力学摩擦、单摆小角近似、电表加载、光学视差、酶促/渗透实验；
  - 排查 **Percent Error / Yield / Difference** 公式分母、**有效数字**（含 `pH = -log[H+]` 对数规则）与图表/拟合线斜率取点规范。
- **调用示例**：
  - `用 ossd-lab-error-analyst 检查我这份 SCH4U 量热实验的误差分析，实测 ΔH 偏低 13.3%。`
  - `Audit my SPH4U projectile motion lab variables, sig figs, and Sources of Error draft.`

### 4. `ossd-voice-polisher` — OSSD 英文草稿教练
- **入口**：[`SKILL.md`](./skills/ossd-voice-polisher/SKILL.md) ｜ **清单库**：[`natural-style-checklist.md`](./skills/ossd-voice-polisher/references/natural-style-checklist.md)
- **定位**：锚定**加拿大 11–12 年级清晰学术英文**，不堆砌生僻大词。支持 `轻度润色` / `均衡打磨`。
- **核心能力**：
  - 区分 **Formal Essay**、**Discussion Post / Reflection**、**Business Report** 的人称、缩写与时态要求（如 `Literary Present Tense`）；
  - 专门排查中文母语学生高频直译雷区（如 `With the development of...`、`There are many students think...`、`due to the fact that`）；
  - 缺证据处标 `[需你补充具体证据]`，绝不代编引文或事实；
  - 固定输出 3 部分：整体诊断 + 带标签逐句对照表 + 2 条个人写作习惯提醒。
- **调用示例**：
  - `帮我用 ossd-voice-polisher 轻度润色这段 ENG4U 论文主体段，保留我的观点并告诉我为什么改。`
  - `Polish this BBB4M discussion post so it sounds natural for Grade 12 without heavy clichés.`

### 5. `de-ai-style-editor` — 中英双语去 AI 味编辑
- **入口**：[`SKILL.md`](./skills/de-ai-style-editor/SKILL.md) ｜ **示例**：[`zh-en-before-after.md`](./skills/de-ai-style-editor/examples/zh-en-before-after.md)
- **手册库**：[`ai-tells-catalog.md`](./skills/de-ai-style-editor/references/ai-tells-catalog.md)（8 大 AI 结构模式 + 中英文黑名单 + 拆结构重写示范）
- **两遍编辑流程**：
  1. **第一遍拆结构**：删宏大首尾与元叙事报幕、打破三连排比与等长节奏、拆掉假深刻二分句（`不是…而是…` / `not just X, it's Y`）、把无必要的加粗列表汤改回自然段；
  2. **第二遍洗用词**：清掉 `赋能/抓手/闭环/delve/tapestry/pivotal` 等高频套词，控制破折号密度与缓冲语叠甲。
- **配套工具**：[`scan_ai_tells.py`](./skills/de-ai-style-editor/scripts/scan_ai_tells.py)（纯 Python 标准库，零外部依赖）：
  - 自动屏蔽 YAML frontmatter、围栏代码块、行内代码、URL 与表格分隔线，降低技术文档误报；
  - 支持多文件批扫、`--compare` 改前/改后对比表、`--rules` 挂载团队/课程自定义词表与正则、`--max-tells` CI 门禁（超限返回退出码 `2`）。
- **调用示例**：
  - `用 de-ai-style-editor 把这篇中文报告重写一遍，先把 AI 味结构拆掉，再洗掉套词。`
  - `Run scan_ai_tells.py on draft.md, then do a structural + lexical de-AI rewrite and compare metrics.`

### 6. `ossd-rubric-pregrader` — 提交前 Level 4 预审官
- **入口**：[`SKILL.md`](./skills/ossd-rubric-pregrader/SKILL.md) ｜ **示例**：[`eng4u-pregrade-snapshot.md`](./skills/ossd-rubric-pregrader/examples/eng4u-pregrade-snapshot.md)
- **矩阵库**：[`level4-audit-matrix.md`](./skills/ossd-rubric-pregrader/references/level4-audit-matrix.md)（安省档位参考 + Essay / Lab / Math / Business / CS / Oral 专属加查项）
- **核心能力**：
  - 原文证据锚定的 **KTCA / KICA 模拟打分总览表**（无权重时不虚构加权总分，明确声明模拟仅供参考）；
  - 按 **提分收益与修改耗时** 排序的 Top 3–5 修改清单（每项仅给方向性示范，不包办重写）；
  - 提交前 30 秒格式排雷（漏答子问题、字数、引文/Works Cited 一一对应、单位/有效数字、AI 使用声明）。
- **调用示例**：
  - `这是我的 ENG4U Essay 初稿和老师 Rubric，用 ossd-rubric-pregrader 严审一下，告诉我先改哪 3 处最提分。`
  - `Pre-grade this CIA4U business report draft against the attached rubric before I submit.`

---

## CLI Tools Reference / 命令行工具参考

> Windows 下使用 `python`，macOS / Linux 下使用 `python3`。全部脚本均已处理 Windows UTF-8 控制台输出。

### `extract_material.py`（课件提取与清洗）

```bash
# 单个课件提取 + 去噪统计
python skills/ossd-framework-distiller/scripts/extract_material.py notes.pdf --stats

# 合并讲义与 Rubric，过滤特定学校页眉水印并保存
python skills/ossd-framework-distiller/scripts/extract_material.py notes.pdf rubric.docx \
  --strip-pattern "School Board Watermark" -o cleaned_pack.md --stats

# 结构化 JSON 输出（含 sha256_prefix、raw_chars、cleaned_chars、reduction_pct）
python skills/ossd-framework-distiller/scripts/extract_material.py slides.pptx --no-notes --json
```

| 参数 | 作用 |
| :--- | :--- |
| `-o, --output <path>` | 写入指定文件（自动创建缺失父目录） |
| `--no-notes` | 提取 PPTX 时跳过演讲者备注 |
| `--strip-pattern <regex>` | 附加自定义去噪正则（可多次传入） |
| `--json` | 输出 JSON 结构与压缩率元数据 |
| `--stats` | 向 `stderr` 输出原始字符、清洗后字符与降噪比例 |
| `--max-chars <N>` | 限制 Markdown 输出长度并附加截断提示 |
| `--fail-on-warning` | 遇疑似扫描件等告警时返回退出码 `2` |

### `scan_ai_tells.py`（AI 味用词与结构扫描，零依赖）

```bash
# 扫描单个或多个文件
python skills/de-ai-style-editor/scripts/scan_ai_tells.py draft.md README.md

# 从标准输入读取并输出 JSON
cat draft.txt | python skills/de-ai-style-editor/scripts/scan_ai_tells.py - --json

# 改前 / 改后量化对比
python skills/de-ai-style-editor/scripts/scan_ai_tells.py --compare before.md after.md

# 挂载自定义规则文件并启用 CI 门禁（总命中 > 3 返回退出码 2）
python skills/de-ai-style-editor/scripts/scan_ai_tells.py draft.md --rules custom_rules.json --max-tells 3
```

自定义 `custom_rules.json` 示例：

```json
{
  "zh_tells": ["下次细心"],
  "en_tells": ["human error"],
  "patterns": [{ "name": "todo_marker", "regex": "\\[TODO\\]" }]
}
```

### `scripts/verify_suite.py`（一键套件校验）

```bash
python scripts/verify_suite.py
```

依次执行：① 全仓 `.py` 语法编译检查；② [`skills-manifest.json`](./skills-manifest.json) 路径与目录一致性校验；③ 全套 `unittest` 测试（含 frontmatter、相对链接、跨技能引用与两个 CLI 的功能测试）。

---

## Installation & Upgrades / 安装与更新

### 1. Clone Repository

```bash
git clone https://github.com/viridian-devx/ossd-skills.git
cd ossd-skills
```

### 2. Install Into Your Agent

每个技能都是独立的 `skills/<skill-name>/` 目录，可全装也可按需单装：

| Agent / 平台 | 推荐目录 |
| :--- | :--- |
| **Antigravity (Global)** | `~/.gemini/config/skills/<skill-name>` |
| **Antigravity (Workspace)** | `<project>/.agents/skills/<skill-name>` |
| **Claude Code / Gemini CLI / Codex** | 复制到对应的 `skills/` 配置目录 |

Windows PowerShell 一键安装全部 6 个技能到 Antigravity 全局目录：

```powershell
New-Item -ItemType Directory -Force -Path "$HOME\.gemini\config\skills" | Out-Null
Copy-Item -Path .\skills\* -Destination "$HOME\.gemini\config\skills\" -Recurse -Force
```

macOS / Linux 一键安装：

```bash
mkdir -p ~/.gemini/config/skills
cp -R skills/* ~/.gemini/config/skills/
```

### 3. Optional Binary Document Dependencies

`.html`、`.htm`、`.txt`、`.md` 以及 `scan_ai_tells.py` 全部仅依赖 **Python 标准库**。仅当需要解析 `.pdf`、`.pptx` 或 `.docx` 时安装：

```bash
pip install -r requirements.txt
```

---

## Quality Assurance & CI / 质量保障

- **CI 矩阵**：[`.github/workflows/ci.yml`](./.github/workflows/ci.yml) 在每次 `push` 与 `pull_request` 上自动验证 `ubuntu-latest` 与 `windows-latest` × Python `3.11` / `3.12`。
- **机器可读清单**：[`skills-manifest.json`](./skills-manifest.json) 完整登记全部 6 个技能的入口、参考资料、示例、脚本、模式与可选依赖，便于自动化工具检索或打包。
- **发布记录与贡献规范**：查看 [`CHANGELOG.md`](./CHANGELOG.md) 与 [`CONTRIBUTING.md`](./CONTRIBUTING.md)。

---

## Academic Integrity Policy / 学术诚信边界

本套件定位为**学习加速器、诊断教练与编辑质检工具**，明确不提供：
- 替学生从零代写需提交评分的 Essay、Lab Report、Discussion Post 或作业正文；
- 代做正在进行的在线 Quiz / Exam；
- 编造、篡改或凑平实验原始数据与学术引用；
- 为规避 AI 检测器而制造错别字、语法病句或无意义洗稿。

`scan_ai_tells.py` 仅输出可解释的**用词与结构编辑信号**，不输出所谓“AI 检测概率”。

---

## FAQ / 常见问题

**Q: 学校用的是 KICA 而不是 KTCA，能直接用吗？**  
可以。全套技能都已兼容 `KTCA / KICA`（*Thinking* 与 *Inquiry* 对应同一维度），沿用你课程大纲中的叫法即可。

**Q: 遇到扫描版或加密 PDF 怎么办？**  
`extract_material.py` 会自动检测：加密 PDF 会提示先解除密码；平均每页文字极少的扫描 PDF 会输出 OCR 告警（加 `--fail-on-warning` 可返回退出码 `2`）。建议先做 OCR 或直接上传清晰截图。

**Q: `ossd-voice-polisher` 和 `de-ai-style-editor` 怎么选？**  
写 OSSD 英文作业、想顺便学会规避中式直译并贴合 11–12 年级学术规范，用 `ossd-voice-polisher`；需要中英双语通用改稿、或重点拆掉 AI 机械段落骨架并用脚本量化前后变化，用 `de-ai-style-editor`。

---

## Related Project / 关联项目

- [**ossd-workbench**](https://github.com/viridian-devx/ossd-workbench) — Bilingual (EN/ZH) local-first OSSD assignment checker, unit study guides, KICA grade simulator, citation verifier, and oral practice workbench.

## License

MIT © 2026 [viridian-devx](https://github.com/viridian-devx)
