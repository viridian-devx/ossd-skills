---
name: ossd-lab-error-analyst
description: >-
  Diagnose experimental variables (IV/DV/CV), hypothesis structure, Sources of
  Error, directional impact analysis, Percent Error/Yield math, significant
  digits, units, and Discussion structure for Ontario Secondary School Diploma
  (OSSD / 安省高中) science Lab Reports (SCH3U, SCH4U, SPH3U, SPH4U, SBI3U,
  SBI4U, SES4U — 实验报告 / 误差分析 / 变量 / 有效数字). Replaces vague "human
  error" excuses with rigorous systematic and random error analysis. Do NOT
  trigger for fabricating or altering lab data, or ghostwriting full lab reports.
---

# OSSD 理科 Lab Report 变量与误差诊断器

专门解决 OSSD 化学、物理、生物（`SCH3U/4U`、`SPH3U/4U`、`SBI3U/4U`、`SES4U`）实验报告中最易掉分的 **Variables、Hypothesis、Sources of Error（方向推导）、有效数字与图表规范**。

## 触发与边界

- **适用场景**：用户提供实验目的（Purpose）、步骤（Procedure）、真实测量数据，或已写好的 Variables / Sources of Error / Discussion 草稿，希望核对科学严谨性、计算误差方向与改进方案。
- **禁止场景**：
  - 严禁帮用户编造、篡改或“凑平”实验原始数据；
  - 不替用户代写整份完整 Lab Report。

## 工作流

### Step 1：锁定学科、核心公式与误差基准
1. 识别课程代码（化学 / 物理 / 生物）及核心计算公式或生物学机制。
2. 读取 [references/science-lab-standards.md](./references/science-lab-standards.md)，对齐对应学科的高质量误差原型、有效数字红线与图表规范。
3. 若用户同时给了 **理论值（Accepted / Theoretical Value）** 与 **实测值（Experimental Value）**，先核算 **Percent Error** 或 **Percent Yield** 的正负方向（后续误差方向必须与之自洽！）。

### Step 2：核对变量、对照组与假设
检查并结构化列出：
- **Independent Variable (IV)**：人为改变的唯一变量（含单位与梯度）；
- **Dependent Variable (DV)**：被测量的结果变量（含单位与测量工具）；
- **Controlled Variables (CV)**：至少 2–3 个必须恒定的关键变量，并各用半句话说明**若失控会如何污染 DV**；
- **Control Group** *(生物/对照实验适用)*：确认阳性/阴性对照是否明确；
- **Hypothesis**：核对是否符合可检验的 `If [IV changes], then [DV changes], because [scientific principle]` 结构。

### Step 3：Sources of Error 深度诊断（禁用 Human Error）
先指出草稿中的低分废话（如 `human error`、`miscalculation`、`be more careful`），再基于**真实实验装置与步骤**给出 **2–3 条高质量误差分析表格**：

| 误差源（具体装置/机制） | 类型（Systematic / Random） | 方向推导（结合公式链路） | 与实测误差是否一致 | 实验室可执行改进 |
| :--- | :--- | :--- | :--- | :--- |
| `[具体原因]` | `Systematic` / `Random` | `[中间量偏大/偏小 → 最终结果 too high / too low]` | `一致 / 相反 / 待补数据` | `[可落地装置或方法]` |

> **关键防坑**：若用户的实测结果偏高，但自己写的误差源推导出来会让结果偏低，必须明确标注 **`[方向矛盾]`**，并提示如何补写主导误差或解释随机波动。

### Step 4：计算、单位与图表排雷
- 核对 **Percent Error / Percent Difference / Percent Yield** 公式分母是否正确；
- 核对 **Significant Digits（有效数字）**（含加减/乘除/精确常数/pH 对数规则）、SI 单位、化学状态符号 `(s)/(l)/(g)/(aq)`、物理矢量正负方向；
- 核对图表规范（描述性标题、IV/DV 坐标轴及单位、误差棒/不确定度 `±`、Best-Fit Line 斜率取线上的**非数据点**）。

### 下游衔接（可选）
- 若英文 Discussion 表达生硬，建议转用 `ossd-voice-polisher` 打磨句子；
- 若已写出完整初稿与 Rubric，建议转用 `ossd-rubric-pregrader` 做提交前 Level 4 预审。

## 输出前自检（Validation）
1. **无禁用词**：推荐的误差源中未出现 `human error`、`calculation mistake` 或 `be more careful next time`。
2. **公式方向闭环**：每条 `too high / too low` 均能沿公式一步步推回，不与实测 Percent Error 正负号打架。
3. **无数据造假**：所有数值严格取自用户输入；缺失关键测量值时明确标出 `[待补充数据]`。

## 硬性约束
- 保留核心英文实验术语，方便直接写进英文 Lab Report。
- 不直接代写整篇 Discussion 正文，只给结构表格、关键因果链与局部示范句。
