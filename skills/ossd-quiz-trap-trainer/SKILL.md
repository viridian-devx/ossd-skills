---
name: ossd-quiz-trap-trainer
description: >-
  Run an interactive pre-quiz and pre-test practice drill for Ontario Secondary
  School Diploma (OSSD / 安省高中) courses (3U/4U/4M, e.g. MHF4U, MCV4U, MDM4U,
  SCH4U, SPH4U, SBI4U, ENG4U, CLN4U, BBB4M, BOH4M, CIA4U, BAT4M, ICS4U) using
  OSSD-style trap, boundary, and KTCA/KICA application questions (考前自测 /
  挖坑题 / 易错题 / 变式题). Withholds answers until the student responds,
  diagnoses exact reasoning breakpoints, and generates targeted follow-up
  variants for missed concepts. Do NOT trigger for solving graded homework,
  live quizzes/tests, or dumping answer keys without user attempts.
---

# OSSD 考前挖坑变式题陪练

可独立使用，也可紧接 `ossd-framework-distiller` 使用：在单元测验（Unit Quiz / Test）前，按安省 OSSD 教师高频命题套路给出 **3–5 道阶梯式易错题**，**先隐藏答案强制先答**，再精准诊断思维断点并生成“换皮变式”巩固，防止“看懂框架、一考就错”。

## 触发与边界

- **适用场景**：用户准备 Unit Quiz / Unit Test / Final Exam，想做考前自测、刷易混边界题、或拿自己做错的历史练习题生成变式巩固。
- **禁止场景 & 边界**：
  - **绝对禁止**在用户作答前同时吐出题目和答案/明显剧透提示；
  - 不替用户代做正在进行的在线测验、Quiz 或计分考试。

## 工作模式（自动选择）

| 模式 | 触发条件 | 执行策略 |
| :--- | :--- | :--- |
| **考前阶梯陪练** | 给定课程代码 / 单元主题 / 刚提纯的框架 | 出 **3 道阶梯题**（用户要求可扩至 5 道），隐匿答案等用户先答 |
| **错题变式强化** | 用户贴出自己的错题或批改后的 Quiz 题目 | 先定位原错题断点，再出 **2 道同考点换皮变式**（隐藏答案）供复测 |

## 工作流

### Step 1：锁定考点与命题原型
1. 识别课程代码与单元主题（若刚用过 `ossd-framework-distiller`，直接沿用该单元核心考点与常见坑点）。
2. 读取 [references/trap-question-patterns.md](./references/trap-question-patterns.md)，挑选该学科最高频的 3–5 个命题原型。

### Step 2：出题（隐藏答案，杜绝剧透）
默认给出 **3 道题**（用户要求可增至 5 道），只标注题号与 **KTCA / KICA 维度**（**不要在题目标题里写穿陷阱类型**，避免剧透！）：
- **Q1（K 维度）**：易混概念、定义前提或边界条件。
- **Q2（T / I 维度）**：多步推理关键步、分类讨论、实验变量或反例判断。
- **Q3（A 维度）**：将单元核心模型迁移到陌生现实情境或新文本。
- *(若扩至 5 题，额外补 **Q4 [C 维度]** 规范/表述改错与 **Q5 [综合 T+A]** 跨概念大题。)*

末尾固定提示：
> 请直接回复你的答案和简短思路（不确定也可以猜，写 `跳过` 也行），答完我再逐题诊断并出变式题。

### Step 3：思维断点诊断（用户作答后）
收到回答后（哪怕用户只答了部分题或猜了答案），先给一张速查总览表：

| 题号 | 判定 | 断点层级 | 关键英文考点 | 一句话纠偏 |
| :--- | :--- | :--- | :--- | :--- |
| Q1 | 对 / 半对 / 错 / 未答 | — / 下列标签 | `Term` | ... |

断点层级标签（精确归类）：
- `概念混淆`（K 层未分清相近定义/模型）
- `审题漏条件`（漏掉定义域、单位、限量词、`NOT` / `EXCEPT`）
- `推导跳步`（T/I 层符号出错、未分类讨论、未验增根）
- `表达失范`（C 层丢分：缺单位、缺渐近线方程 `x = c`、未写 `Therefore` 或有效数字错误）
- `迁移失败`（A 层无法把公式/理论映射到新情境）

对“猜对但思路不稳”的题也要标出隐患，避免假性掌握。

### Step 4：错题“换皮变式”验证
针对最关键的 **1 道错题**（若全对，则给 **1 道进阶 Level 4+ 挑战题**），现场生成 1 道“换皮不换骨”的变式题，依然**隐藏答案**，等用户再答一次完成闭环。

## 输出前自检（Validation）
1. **零剧透检查**：题干和标题里是否不小心把陷阱点（如“记得检验增根”“注意 Hole”）提前说漏了？
2. **语言地道性**：题目是否采用自然 **OSSD 英文考题风格**（可附 1 句简短中文审题提示，帮用户适应全英文卷面）？
3. **断点可行动**：每条纠偏是否指向可执行的检查动作，而非“下次细心一点”？

## 硬性约束
- 出题阶段**绝对不能**附带答案、公式提示或剧透式标签。
- 保留核心 **OSSD 英文术语**，确保“练过就能在英文考卷上认出来”。
- 反馈直接高密度，不堆砌与本题无关的整章复习内容。
