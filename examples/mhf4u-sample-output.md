## MHF4U — Rational Functions (有理函数) 核心提纯卡
> 模式：`标准 KTCA 模式` ｜ 学科侧重：`数学类 (MHF4U)` ｜ 输入保留：`已演示过滤背景引入与重复例题，保留全部定义、条件与作图规范`

*(示例说明：本文件用于展示 `templates/output-card-template.md` 的标准输出形态与信息密度。)*

### 1. 噪音切除 & 单元核心骨架（Big Ideas）
- **可跳过内容（低价值噪音）**：
  - 单元开篇“桥梁设计/药物浓度故事”等情绪化引入段落（不直接对应解题步骤，仅作直观引子）。
  - 与首个基础例题结构完全一致的第 2、第 3 道同型代入练习（只留 1 道标准题 + 含 Hole 的变式题）。
- **本单元主线骨架**：
  - **主线 1**：`分母 = 0` 的解 → 先**因式分解**再约分 → 约掉的因子产生 **Hole（可去间断点）**，未约掉的因子产生 **Vertical Asymptote（垂直渐近线）**。
  - **主线 2**：分子次数 $n$ 与分母次数 $m$ 对比 → 决定 **End Behaviour**（$n < m \Rightarrow y=0$；$n = m \Rightarrow y = a_n/b_m$；$n = m + 1 \Rightarrow$ 斜渐近线 Oblique Asymptote）。
  - **主线 3**：解有理不等式 → **严禁直接交叉相乘**（分母符号未知） → 移项通分使右侧为 0 → 用根与渐近线切分区间做 **Sign Chart（符号表）**。

### 2. KTCA / KICA 四维拿分拆解
- **K（Knowledge & Understanding｜必背定义与边界）**
  - **Domain（定义域）**必须基于**约分前**的原始分母求限制条件；约分后的简化式只用来算 Hole 的 y 坐标和画图。
  - **Hole vs. Vertical Asymptote**：因子 $(x-c)$ 被上下约掉 ⇒ `Hole at (c, f_simplified(c))`（若分母仍保留 $(x-c)$ 则仍是 VA，不是 Hole）。
- **T / I（Thinking & Inquiry｜深挖角度与常见坑点）**
  - 高频问法：“*Explain why a graph can cross a horizontal asymptote, but never a vertical asymptote.*” — VA 来自定义域禁区，而 HA 只描述 $x \to \pm\infty$ 的远端趋势，局部完全可以穿过。
  - 常见坑点：解有理方程后忘记检验 **Extraneous Roots（增根）**（代回原分母为 0 必须舍去）；不等式题漏掉“分母为 0 的点只能用空心/圆括号”。
- **C（Communication｜高分英文表达与规范）**
  - **必用术语/句式**：`As x approaches a from the left/right, f(x) approaches ±∞.`（写渐近线行为时的标准表述）；`Therefore, the solution set is x ∈ (...)`（统一 Interval Notation）。
  - **格式扣分点**：作图必须标出 `x/y` 轴标签与刻度、虚线渐近线并写方程（如 `x = 2`, `y = 0`）、空心圆 Hole 坐标、截距；不等式最终区间不可混用闭/开括号。
- **A（Application｜现实案例与迁移）**
  - `[补充建议]` 典型迁移题为“药液稀释浓度 / 平均成本函数 $C(x) = \text{fixed}/x + \text{variable}$”：需先写出实际定义域（如 $x > 0$ 或时间 $t \ge 0$），再解释 HA 的现实意义（长期稳定浓度或最低单位成本）。

### 3. 中英双语高频术语速查表

| OSSD 英文原词 | 中文直觉解释（1 句话） | 常见考法 / 易混点 |
| :--- | :--- | :--- |
| `Vertical Asymptote (VA)` | 让分母为 0 且无法约掉的竖直“墙” | 必须写方程 `x = c`，不能只写数字 `c` |
| `Horizontal Asymptote (HA)` | $x \to \pm\infty$ 时图像趋近的水平参考线 | 图像**可以**在有限处穿过 HA |
| `Removable Discontinuity (Hole)` | 分子分母公因子约掉后留下的“缺口点” | 求 y 值要代进**约分后**的式子 |
| `Oblique / Slant Asymptote` | 分子次数比分母大 1 时出现的斜线趋势 | 用长除法求商，**舍去余数部分** |
| `Extraneous Root` | 代数变形算出来但让原分母为 0 的假解 | 必须显式写 `inadmissible` / `rejected` |
| `End Behaviour` | $x$ 趋向正负无穷时 $f(x)$ 的走向 | 常用箭头记号 `As x → +∞, y → 0⁺` |
| `Sign Chart / Interval Table` | 把所有零点和 VA 排成区间测正负的表 | 严格不等式 `<`/`>` 不含零点，VA 永远不含 |

### 4. Level 4 (80%–100%) 自检清单
1. **[偏 K/T 边界检验]**：如果 $f(x) = \frac{(x-2)^2}{(x-2)(x+3)}$，在 $x=2$ 处是 Hole 还是 VA？如果是 Hole，如何确定它是否还在函数 Domain 内？
   - *达标判据*：能先判断分母约分后不再含 $(x-2)$ 因此是 **Hole**，写出坐标 $(2, 0)$，并强调 $x \ne 2$ 仍保留在原始 Domain 中。
2. **[偏 T/C 逻辑表达]**：请用英文解释为什么解 $\frac{x+1}{x-3} > 2$ 时不能直接把 $(x-3)$ 乘到右边。
   - *达标判据*：能指出 *the sign of (x − 3) is unknown*，因此直接相乘无法判断是否需要 *reverse the inequality sign*，并提出 *move to one side and use a sign chart*。
3. **[偏 A 迁移应用]**：某产品单位平均成本为 $A(n) = \frac{5000}{n} + 12$（$n$ 为产量），它的 HA $y=12$ 代表什么商业含义？现实中 $n$ 能不能取到 0 或负数？
   - *达标判据*：能点明产量极大时固定成本被摊薄、单价趋近单位变动成本 \$12，并给出合理定义域 $n > 0$（或正整数）。
