# ossd-skills

> **OSSD 高分学习与表达质检 Agent Skills 套件（6-Skill Suite）**  
> Six modular, bilingual (EN/ZH) `SKILL.md` Agent Skills covering the full Ontario Secondary School Diploma (OSSD) workflow — from messy unit notes to clear, natural, Level 4 (80%–100%) writing and submissions.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Format: SKILL.md](https://img.shields.io/badge/Format-SKILL.md-green.svg)](./skills)
[![Skills: 6](https://img.shields.io/badge/Skills-6-orange.svg)](#skills-overview--技能总览)

## Full OSSD Workflow / 全流程协同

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

## Skills Overview / 技能总览

| Skill | 适用阶段 | 核心产出 | 学术诚信边界 |
| :--- | :--- | :--- | :--- |
| [**`ossd-framework-distiller`**](./skills/ossd-framework-distiller/SKILL.md) | 单元初 / 看讲义 / 读 Rubric | 噪音切除、Big Ideas 骨架、KTCA/KICA 四维拆解、Rubric 映射表、双语术语表与 Level 4 自检卡；附带多格式课件清洗脚本 `extract_material.py` | 不做逐段翻译，不代写作业正文 |
| [**`ossd-quiz-trap-trainer`**](./skills/ossd-quiz-trap-trainer/SKILL.md) | Quiz / Unit Test 考前 | 3–5 道阶梯式易错挖坑题（强制先隐藏答案）、断点层级诊断表、换皮变式巩固题 | 不提前剧透答案，不代做在线计分测验 |
| [**`ossd-lab-error-analyst`**](./skills/ossd-lab-error-analyst/SKILL.md) | 理科实验报告（`SCH/SPH/SBI/SES`） | IV/DV/CV 变量与假设审查、禁用 `human error` 的 Systematic/Random 误差方向推导表、Percent Error/Yield 与有效数字/pH 对数规则排雷 | 严禁编造或篡改实验原始数据，不代写整份报告 |
| [**`ossd-voice-polisher`**](./skills/ossd-voice-polisher/SKILL.md) | OSSD 英文写作打磨 | 按文体校准自然 Grade 11–12 学术英文、纠正中式翻译腔、带问题标签与理由的对照表 | 不从零代写，不以规避 AI 检测为目标 |
| [**`de-ai-style-editor`**](./skills/de-ai-style-editor/SKILL.md) | 中英双语深度去 AI 味 | 两遍编辑（**先拆机械结构，再洗套词**），消除三段排比、二分句、加粗列表汤与低爆发节奏；附零依赖扫描脚本 `scan_ai_tells.py` | 不编造事实/引用，不以绕过 AI 检测为目标 |
| [**`ossd-rubric-pregrader`**](./skills/ossd-rubric-pregrader/SKILL.md) | 正式提交前终审 | 对照 Rubric 模拟 KTCA/KICA 档位（不编造缺失权重）、Top 3–5 高性价比修改清单、30 秒格式排雷 | 不重写全文，仅提供模拟参考评分 |

> **KTCA = KICA 兼容**：全套技能统一兼容安省不同教育局/学校混用的两种缩写（*Thinking* 与 *Inquiry* 指向 *Growing Success* Achievement Chart 同一维度），且**严格禁止编造未提供的评分权重**。

## Repository Structure / 目录结构

```text
ossd-skills/
├── skills/
│   ├── ossd-framework-distiller/
│   │   ├── SKILL.md
│   │   ├── references/
│   │   │   ├── ktca-rubric-guide.md
│   │   │   └── subject-profiles.md
│   │   ├── templates/output-card-template.md
│   │   ├── scripts/extract_material.py
│   │   └── examples/mhf4u-sample-output.md
│   ├── ossd-quiz-trap-trainer/
│   │   ├── SKILL.md
│   │   └── references/trap-question-patterns.md
│   ├── ossd-lab-error-analyst/
│   │   ├── SKILL.md
│   │   └── references/science-lab-standards.md
│   ├── ossd-voice-polisher/
│   │   ├── SKILL.md
│   │   └── references/natural-style-checklist.md
│   ├── de-ai-style-editor/
│   │   ├── SKILL.md
│   │   ├── references/ai-tells-catalog.md
│   │   └── scripts/scan_ai_tells.py
│   └── ossd-rubric-pregrader/
│       ├── SKILL.md
│       └── references/level4-audit-matrix.md
├── tests/
│   ├── test_extract_material.py     # extract_material.py 单元测试
│   ├── test_scan_ai_tells.py        # scan_ai_tells.py 单元测试
│   └── test_skills_integrity.py     # 全套件 frontmatter / 链接 / 交叉引用校验
├── requirements.txt                 # 可选依赖（仅 PDF/PPTX/DOCX 提取需要）
├── LICENSE                          # MIT
└── README.md
```

## Installation / 安装使用

### 1. Clone Repository

```bash
git clone https://github.com/viridian-devx/ossd-skills.git
```

### 2. Install All or Selected Skills

将 `skills/` 下需要的子文件夹复制到你所用 Agent 的 skills 目录即可（每个 Skill 都可独立使用，也可成套联动）：

- **Antigravity (Global)**：`~/.gemini/config/skills/<skill-name>`
- **Antigravity (Workspace)**：`<project>/.agents/skills/<skill-name>`
- **Claude Code / Gemini CLI / Other `SKILL.md`-compatible tools**：复制到对应 `skills/` 目录。

PowerShell 一键安装全部 6 个技能到 Antigravity 全局目录：

```powershell
Copy-Item -Path .\skills\* -Destination "$HOME\.gemini\config\skills\" -Recurse -Force
```

### 3. Optional Python Dependencies (for `extract_material.py`)

`.html`、`.htm`、`.txt`、`.md` 仅依赖 Python 标准库。解析 `.pdf`、`.pptx` 或 `.docx` 时安装：

```bash
pip install -r requirements.txt
```

运行课件提取清洗脚本（Windows 使用 `python`，macOS / Linux 使用 `python3`）：

```bash
python skills/ossd-framework-distiller/scripts/extract_material.py path/to/notes.pdf rubric.docx -o cleaned_pack.md --stats
```

运行中英双语 AI 味用词与结构扫描脚本（纯标准库，零额外依赖）：

```bash
python skills/de-ai-style-editor/scripts/scan_ai_tells.py path/to/draft.md
```

## Running Tests / 运行测试

```bash
python -m unittest discover -s tests -v
```

`tests/` 会同时校验：
- 全部 6 个技能的 `SKILL.md` YAML frontmatter（`name`、`description`）与相对路径链接有效性；
- 跨技能引用（`ossd-*`）与实际目录名一致性；
- `extract_material.py` 的噪音清洗、重复页眉去除、HTML/DOCX/PPTX 提取、多文件合并与异常退出行为；
- `scan_ai_tells.py` 的中英文套词命中、二分句/加粗列表汤/开头重复检测、干净文本误报率与 `--json` 输出。

## Sample Output / 提纯卡示例

查看 [skills/ossd-framework-distiller/examples/mhf4u-sample-output.md](./skills/ossd-framework-distiller/examples/mhf4u-sample-output.md)。

## Related Project

- [ossd-workbench](https://github.com/viridian-devx/ossd-workbench) — Bilingual (EN/ZH) local-first OSSD assignment checker, unit study guides, KICA grade simulator, citation verifier, and oral practice workbench.

## License

MIT © 2026 [viridian-devx](https://github.com/viridian-devx)
