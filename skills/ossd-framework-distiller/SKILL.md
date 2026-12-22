---
name: ossd-framework-distiller
description: >-
  Distill lengthy or messy Ontario Secondary School Diploma (OSSD / 安省高中)
  course materials (Unit Notes, Brightspace/D2L, TVO ILC, Google Classroom
  readings, slides, PDF/PPTX/DOCX/HTML exports, or Assignment Briefs & Rubrics
  for 3U/4U/4M courses such as ENG4U, ESLEO, MHF4U, MCV4U, MDM4U, SCH4U, SPH4U,
  SBI4U, BBB4M, BOH4M, CIA4U, BAT4M, CLN4U, CGW4U, ICS4U) into a compact
  Big-Ideas skeleton, KTCA/KICA four-dimensional scoring map, bilingual glossary,
  and Level 4 (80%-100%) self-check card. Do NOT trigger for casual chat,
  word-for-word full-text translation, or ghostwriting graded assignments/essays.
---

# OSSD 课程逆向提纯器（KTCA / KICA 框架拆解助手）

将冗长杂乱的加拿大安省高中（OSSD）英文课程资料，按安省教育部 *Growing Success* **Achievement Chart 四维评分体系**（多数学校称 **KTCA**：Knowledge / Thinking / Communication / Application，部分学校称 **KICA**：*Inquiry* 对应 *Thinking*）与 **Level 4 (80%–100%)** 得分要求进行逆向降噪与结构化提纯。

## 触发与边界

- **适用场景**：用户贴入或上传 OSSD 课程代码、Unit Notes、PPT/PDF/DOCX/HTML 讲义、Brightspace/D2L 网课 Reading、Assignment Brief 或 Rubric，希望快速抓出核心骨架、评分重点与中英双语考前速查卡。
- **禁止场景 & 建设性转向**：
  - 不做逐段全文翻译（改为重组框架 + 关键英文原词速查）；
  - 不替用户代写需提交评分的 Essay / Lab Report / Assignment / Discussion Post。遇到代写请求时，明确拒绝代写正文，但主动提供 **Rubric 逆向拆解 + 段落/步骤框架 + 学术句式模板 + Level 4 自检清单**。

## 工作模式（自动选择）

根据用户输入内容，自动进入以下 3 种模式之一：

| 模式 | 触发条件 | 核心产出侧重 |
| :--- | :--- | :--- |
| **标准 KTCA 模式** | 仅提供课程笔记 / Reading / PPT / PDF | 噪音切除 + Big Ideas + KTCA 四维拆解 + 术语表 + Level 4 自检 |
| **Rubric 逆向映射模式** | 同时提供课程资料 **和** Assignment Brief / Rubric | 在标准模式基础上，增加 **Rubric Level 4 映射表**，锁定隐含失分点 |
| **纯 Rubric 逆向规划模式** | 仅提供 Assignment Brief / Rubric（无讲义） | 跳过“噪音切除”，改为拆解评分动词、权重提示、任务步骤与得分陷阱 |

## 工作流（按顺序执行）

### Step 1：文件预处理（仅当提供本地文件时）
1. 如果用户提供本地 `.pdf` / `.pptx` / `.docx` / `.html` / `.txt` / `.md` 文件，先运行 [scripts/extract_material.py](./scripts/extract_material.py) 清洗噪音与重复页眉页脚（支持多文件合并，如同时传入讲义与 Rubric）：
   - Windows：`python scripts/extract_material.py "path/to/notes.pdf" --stats`
   - macOS / Linux：`python3 scripts/extract_material.py "path/to/notes.pdf" --stats`
   - 进阶选项：`-o cleaned.md`（写入文件）、`--json`（输出含 SHA-256 与去噪率的 JSON 元数据）、`--strip-pattern "水印文字"`（过滤特定学校页眉水印）、`--fail-on-warning`（遇扫描件告警时返回退出码 `2`）。
2. 若脚本提示 PDF 几乎无文字（可能是扫描件），告知用户需要 OCR 或直接上传清晰截图，不要编造缺失内容。
3. 若输入极其冗长（如整章 40+ 页），先按单元标题/大纲拆出结构，再聚焦用户指定的小节或与 Rubric 相关的章节；若未指定，先提纯主干并标注 `[范围提示]`。

### Step 2：识别课程代码与学科侧重
1. 从用户输入中识别 OSSD 课程代码（如 `ENG4U`、`MHF4U`、`SCH4U`、`BBB4M`、`ICS4U` 等）；若未提供，根据内容推断最接近的学科类别并标注 `[推断类别]`（不要因缺课程代码而停下来反问）。
2. 读取 [references/subject-profiles.md](./references/subject-profiles.md)，锁定对应学科的 KTCA 侧重点、格式扣分点与高频坑点。
3. 检查是否包含 Assignment Brief / Rubric，确定工作模式，并读取 [references/ktca-rubric-guide.md](./references/ktca-rubric-guide.md) 对齐 Level 4 评语特征与评分动词深度。

### Step 3：噪音切除与核心骨架（Big Ideas）
- **标准 / 映射模式**：明确列出原文中**可以跳过不读**的低价值内容（冗长背景故事、重复性举例、过渡性寒暄、网课操作提示），并用 3–5 条树状脉络提炼 **Big Ideas**（展示因果、对比、推导或条件关系）。
- **压缩原则**：长讲义尽量将精读负担压至原文 **20%–30% 以内**；但**短小高密度材料**（如数学公式表、评分 Rubric、实验步骤）**严禁硬砍信息**，宁可保留完整条件、单位与条款。
- **纯 Rubric 模式**：跳过噪音切除，改用 3–5 步拆出任务目标与必交产物（Deliverables / Artifacts）。

### Step 4：KTCA / KICA 四维拿分拆解
严格按照 [references/ktca-rubric-guide.md](./references/ktca-rubric-guide.md) 将高价值内容归位到 4 个维度：
- **K (Knowledge & Understanding)**：精简核心概念、定理、公式及**前提/失效边界条件**。
- **T (Thinking / Inquiry)**：Quiz、Lab、Essay 或 Case Study 高频 “Why / How / Compare / Evaluate” 深挖视角、反例与常见挖坑点。
- **C (Communication)**：高分作业必备的**原版英文学术术语**、高频论证句式模板与格式规范（MLA/APA、有效数字、单位、FBD、UML、曲线位移标注等）。
- **A (Application)**：跨场景迁移步骤与现实案例（商科/社科优先加拿大本土或国际常见案例；理科突出 STSE 联系）。

### Step 5：按模板输出标准化提纯卡
严格遵循 [templates/output-card-template.md](./templates/output-card-template.md) 的 4 个固定模块输出（含可检验的 Level 4 达标判据）。参考示例见 [examples/mhf4u-sample-output.md](./examples/mhf4u-sample-output.md)。

## 输出前自检（Validation）

正式输出前快速核对以下 4 项：
1. **无逐段翻译**：结构已按 Big Ideas + KTCA 重组，未照抄原文段落顺序。
2. **原词可识别**：核心术语均保留英文原词 + 一句中文直觉解释，术语表聚焦高频考点（通常 5–12 条）。
3. **来源诚实**：原文没有的案例、补充条件或推断出的类别均已标注 `[补充建议]` / `[推断类别]`，**未编造**原文未给出的分值权重（如 25%/25%/25%/25%）。
4. **未越界代写**：若涉及作业/论文，仅提供框架、句式模板与自检标准，不包含可直接照抄提交的成品正文。

## 硬性约束（Guardrails）

1. **禁止逐段翻译**，禁止无意义的开场寒暄和空泛的“建议多刷题/好好复习”。
2. **保留英文原词**，避免“中文看懂、英文考卷不认识”。
3. **区分 `[原文依据]` 与 `[补充建议]`**，严禁把模型自带例子伪装成课程大纲必考内容。
4. **高密度表达**：每条要点控制在 1–2 句话内，直击得分动作与失分坑。
