# `ossd-lab-error-analyst` 诊断示例 — SCH4U Calorimetry Lab

> 场景：学生用咖啡杯量热计测定 `NaOH` 溶解焓 $\Delta H_{\text{soln}}$，实测 `|\Delta H| = 38.6 kJ/mol`，教材参考值 `44.5 kJ/mol`（Percent Error = `-13.3%`，实测偏低），草稿原话写了 *"There was human error and we might have miscalculated."*

## 1. 误差方向基准校验

- $\text{Percent Error} = \frac{38.6 - 44.5}{44.5} \times 100\% = -13.3\%$ → 实测 $|\Delta H|$ **偏小（underestimated）**。
- 原草稿禁用写法：`human error` 与 `might have miscalculated` 均属于空泛个人失误，建议全部移除。

## 2. Variables & Hypothesis 核查

- **IV**：溶解的 `NaOH(s)` 质量（g） `[待补充具体梯度]`
- **DV**：溶液最大温升 $\Delta T$（°C），用温度计测量
- **CV**：溶剂水体积（如 `100.0 mL`，避免质量 $m$ 变化影响 $q=mc\Delta T$）、初始水温、搅拌速率、容器材质
- **Hypothesis**：若符合放热溶解原理，可写成 *If the mass of dissolved NaOH(s) increases in a fixed volume of water, then the temperature rise (ΔT) will increase proportionally, because ΔH = −q/n scales with moles dissolved.*

## 3. Sources of Error 诊断表

| 误差源（具体装置/机制） | 类型 | 方向推导（公式链路） | 与实测 `-13.3%` 是否一致 | 实验室可执行改进 |
| :--- | :--- | :--- | :--- | :--- |
| 反应热量散失到空气或被泡沫杯/温度计吸收 | `Systematic` | 实际留在溶液中的热量 $q$ 减少 → 测得 $\Delta T$ 偏小 → 按 $q=mc\Delta T$ 算出的 $|\Delta H|$ **偏小** | **一致** | 加装隔热盖并减少开盖搅拌；采集冷却阶段温度-时间曲线外推回混合时刻的理想最高温 |
| `NaOH(s)` 易潮解（hygroscopic），称量前吸收空气中水分 | `Systematic` | 称得总质量含水分 → 实际参与溶解的纯 `NaOH` 摩尔数 $n$ 偏小 → $\Delta T$ 偏低而代入分母的 $n$ 却偏大 → $|\Delta H| = |q|/n$ **偏小** | **一致** | 快速称量并密封保存药品瓶；改用干燥器预存样品 |
| 读取模拟温度计刻度时存在视差与 `±0.5 °C` 分辨率限制 | `Random` | 使 $\Delta T$ 在真值上下波动，降低重复实验精密度 | 解释离散度，不单独解释单向 `-13.3%` | 改用分辨率 `±0.1 °C` 的数字温度传感器并至少做 3 次重复实验取均值 |

## 4. 有效数字与格式排雷

- 中间步骤（计算 $q$、$n$）多保留 1–2 位，仅在最终 $\Delta H$ 结果处按最短有效数字修约；
- 写出热化学方程式或结果符号时，明确标注**放热为负号**（如 `-38.6 kJ/mol`）与状态符号 `(s)` / `(aq)`。
