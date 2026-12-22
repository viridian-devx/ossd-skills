# ossd-framework-distiller

> **OSSD 课程逆向提纯器（KTCA / KICA 框架拆解助手）**  
> An Agent Skill that distills lengthy Ontario Secondary School Diploma (OSSD) course materials into a compact **Big-Ideas skeleton**, **KTCA/KICA scoring map**, **bilingual glossary**, and **Level 4 (80%–100%) self-check card**.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Skill Format: SKILL.md](https://img.shields.io/badge/Format-SKILL.md-green.svg)](./SKILL.md)

## What It Does / 核心能力

- **3 Auto-Selected Modes / 三种自动模式**：
  - `标准 KTCA 模式`：仅传入讲义/阅读材料时，切除噪音并提炼骨架与四维拿分点。
  - `Rubric 逆向映射模式`：同时传入讲义与 Assignment Brief / Rubric 时，生成 **Rubric Level 4 映射表**，锁定隐形失分暗坑。
  - `纯 Rubric 逆向规划模式`：仅传入作业要求 / Rubric 时，拆解评分动词、必交产物与执行步骤。
- **KTCA = KICA Compatible**：兼容安省各校混用的两种缩写（*Thinking* 与 *Inquiry* 指向同一维度），遵循 *Growing Success* Achievement Chart 体系，且**不编造未提供的维度权重**。
- **Academic Integrity First / 学术诚信边界**：拒绝逐段全文翻译与代写需提交评分的 Essay / Lab Report / Assignment，改为输出结构框架、英文学术句式模板与可检验的 Level 4 达标判据。
- **Cross-Platform Material Extractor / 课件清洗脚本**：附带 `scripts/extract_material.py`，支持 `.pdf`、`.pptx`、`.docx`、`.html`、`.htm`、`.txt`、`.md`：
  - 自动去除页码与多页/多幻灯片重复页眉页脚（Brightspace / D2L / OVS / VHS 等网课导出版式）
  - 规整 PDF 连字字符（`ﬁ`, `ﬂ` 等）与零宽空白，并对疑似扫描版 PDF 给出 OCR 警告
  - 保留 **DOCX 正文与 Rubric 表格的真实阅读顺序** 及标题层级
  - 提取 **PPTX 组合图形（Group Shapes）标注与演讲者备注（Speaker Notes）**
  - 结构化转换 HTML（移除 `nav` / `footer` / `script` / `style`，保留标题、列表、表格）
  - 支持多文件合并输入、`--stats` 去噪统计、`--max-chars` 截断提示与 Windows UTF-8 控制台输出

## Repository Structure / 目录结构

```text
ossd-framework-distiller/
├── SKILL.md                         # Skill 主指令（触发描述、工作流、模式与约束）
├── references/
│   ├── ktca-rubric-guide.md         # KTCA/KICA 四维标准、Level 3 vs 4 分水岭与高频动词解码
│   └── subject-profiles.md          # 6 大类 OSSD 学科配置（数学/理科/英语与ESL/人文社科法学/商科经济/CS）+ 兜底规则
├── templates/
│   └── output-card-template.md      # 4 模块标准化输出模板（含 Rubric 映射表与达标判据）
├── scripts/
│   └── extract_material.py          # 本地课件提取与噪音清洗脚本
├── examples/
│   └── mhf4u-sample-output.md       # MHF4U 有理函数单元提纯卡示例
├── tests/
│   └── test_extract_material.py     # 提取脚本自动化单元测试（stdlib unittest）
├── requirements.txt                 # 可选依赖（仅 PDF/PPTX/DOCX 需要）
├── LICENSE                          # MIT
└── README.md
```

## Installation / 安装使用

### 1. As an Agent Skill

将整个 `ossd-framework-distiller` 文件夹放入你所用 Agent 的 skills 目录：

- **Antigravity (Global)**：`~/.gemini/config/skills/ossd-framework-distiller`
- **Antigravity (Workspace)**：`<project>/.agents/skills/ossd-framework-distiller`
- **Claude Code / Gemini CLI / Other `SKILL.md`-compatible tools**：复制或 clone 到对应的 `skills/` 目录即可。

```bash
git clone https://github.com/viridian-devx/ossd-framework-distiller.git
```

### 2. Optional Python Dependencies (for PDF / PPTX / DOCX)

`.html`、`.htm`、`.txt`、`.md` 仅依赖 Python 标准库，无需安装任何包。若需解析 `.pdf`、`.pptx` 或 `.docx`：

```bash
pip install -r requirements.txt
```

### 3. CLI Usage of `extract_material.py`

```bash
# 提取单个课件并输出去噪统计（Windows 用 python；macOS/Linux 用 python3）
python scripts/extract_material.py path/to/unit_notes.pdf --stats

# 同时合并讲义与 Rubric，保存为干净 Markdown
python scripts/extract_material.py notes.pdf rubric.docx -o cleaned_pack.md --stats

# 提取 PPTX 时跳过演讲者备注
python scripts/extract_material.py slides.pptx --no-notes -o slides.md
```

## Sample Output / 效果示例

查看 [examples/mhf4u-sample-output.md](./examples/mhf4u-sample-output.md) 了解一次完整的 `MHF4U` 有理函数单元逆向提纯输出。

## Running Tests / 运行测试

```bash
python -m unittest discover -s tests -v
```

## Related Project

- [ossd-workbench](https://github.com/viridian-devx/ossd-workbench) — Bilingual (EN/ZH) local-first OSSD assignment checker, unit study guides, KICA grade simulator, citation verifier, and oral practice workbench.

## License

MIT © 2026 [viridian-devx](https://github.com/viridian-devx)
