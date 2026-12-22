# OSSD 分学科高频“挖坑题”出题原型库

出题时**仅抽取机制，严禁把下列“陷阱名称”直接写进题目小标题里**。

## 1. 数学类（`MCR3U` / `MHF4U` / `MCV4U` / `MDM4U`）

- **定义域与增根**：对数方程忘记检验真数 $>0$；分式方程/根式方程忘记排除增根（Extraneous Roots）。
- **Hole vs. Vertical Asymptote**：分子分母有公因式时，误把可去间断点（Hole）当成垂直渐近线，或忘记约分前的原始定义域限制。
- **导数与极值（`MCV4U`）**：$f'(c)=0$ 未必是极值（如 $x^3$ 在 $x=0$）；闭区间优化题忘记对比**区间端点（Endpoints）**。
- **向量与空间几何（`MCV4U`）**：混淆 Dot Product（结果是标量）与 Cross Product（结果是向量）；$\mathbb{R}^3$ 中误把“方向向量不平行”直接等同于“相交”（漏掉 Skew Lines 异面直线）。
- **不等式变号**：两边乘除负数未变号，或对符号未知的分母直接交叉相乘。
- **概率条件（`MDM4U`）**：混淆 Independent 与 Mutually Exclusive 事件；混淆放回（Binomial）与不放回（Hypergeometric）模型适用条件。

## 2. 自然科学类（`SCH3U/4U` / `SPH3U/4U` / `SBI3U/4U`）

- **化学（`SCH4U`）**：未先判断 Limiting Reagent 就直接算产率；Le Chatelier's Principle 中误以为加入催化剂或纯固体/纯液体会移动平衡；ICE Table 中未检验“100 倍 / 5% 忽略 $x$ 近似”是否合法；弱酸强碱滴定误把 $pH=7$ 当等当点。
- **物理（`SPH4U`）**：斜面或斜向上拉物体时误把 Normal Force 写成 $F_N = mg$；运动学/动量忽略矢量正负方向；未把 `cm`、`g`、`km/h` 换算为 SI 单位直接代公式。
- **生物（`SBI4U`）**：混淆 Transcription 与 Translation 的场所及碱基（T vs. U）；混淆 Mitosis 与 Meiosis 的染色体数/姐妹染色单体分离阶段；混淆 Negative vs. Positive Feedback；实验题把 Control Group 与 Experimental Group 结论写反。

## 3. 英语、人文与法学类（`ENG4U` / `HZT4U` / `HSB4U` / `CHY4U` / `CLN4U`）

- **复述 vs. 分析**：给出短引文，测试学生停留在 Plot Summary，还是能拆解文学手法（Irony, Symbolism, Juxtaposition）如何推动 Theme。
- **伪论点改写**：给出无法辩驳的事实陈述或过宽主题词，要求改写为可论证的 Thesis Statement。
- **相关性 vs. 因果 / 史料偏见（`HSB4U / CHY4U`）**：区分 Correlation vs. Causation，或识别 Primary Source 中的立场偏见与局限。
- **法条脱节（`CLN4U`）**：给出简化案件情境，检查是否按 IRAC 把法条规则真正 **Apply** 到具体事实，而不是背完定义就停。

## 4. 商科、金融与经济类（`BBB4M` / `BOH4M` / `CIA4U` / `BAT4M`）

- **曲线位移陷阱（`CIA4U`）**：混淆自身价格变动（Movement along the curve）与非价格因素导致的整条平移（Shift of the curve）；混淆 Binding vs. Non-binding Price Ceiling/Floor；混淆 Nominal vs. Real GDP。
- **模型边界陷阱（`BBB4M / BOH4M`）**：把公司内部因素（SWOT 的 S/W）与外部环境因素（SWOT 的 O/T 或 PESTEL）故意混排考区分。
- **会计概念陷阱（`BAT4M`）**：混淆 Net Income 与 Cash Flow；混淆 Accrual Accounting 与 Cash Basis 的收入确认时点。

## 5. 计算机科学类（`ICS3U` / `ICS4U`）

- **边界与越界（Off-by-One）**：循环条件 `<` 与 `<=`、空数组/单元素/重复值输入时崩溃。
- **引用 vs. 内容比较**：Java 等语言中误用 `==` 比较字符串/对象内容而非 `.equals()`。
- **递归陷阱**：漏掉或写错 Base Case、参数未向终止条件收敛导致栈溢出（StackOverflowError）。
- **复杂度误判**：忽略嵌套循环/内部 API 的真实时间复杂度，或混淆最好与最坏情况 Big-O。
