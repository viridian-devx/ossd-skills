# OSSD 理科 Lab Report 误差分析与规范参考

## 1. 绝对禁止的低分写法（Error vs. Mistake）

在 OSSD 理科评分中，下列写法属于**个人失误（Mistake/Blunder）**或空话，通常直接落入 Level 2 甚至不得分：

- `Human error`（未指向具体仪器、环境或物理/化学机制）
- `We might have miscalculated / pressed the wrong button`（计算/操作失误不是实验误差）
- `We didn't follow instructions properly`（违规操作不是系统/随机误差）
- 改进建议写 `Be more careful next time`（无法在实验设计上验证）

## 2. 分学科高频高质量误差源（附方向推导）

### 化学（`SCH3U` / `SCH4U`）
- **量热实验（Calorimetry, $q = mc\Delta T$）**：
  - *Heat loss to surroundings / absorbed by calorimeter*（Systematic）→ 实测 $\Delta T$ 偏小 → 计算出的 $|q|$ 和 $|\Delta H|$ **偏小**。
  - 改进：使用绝热更好的带盖量热计，或用温度-时间冷却曲线外推校正。
- **滴定实验（Titration）**：
  - *Overshooting the endpoint*（Systematic）或滴定管尖端气泡在滴定中排出（Systematic）→ 记录消耗的标准液体积 $V$ 偏大 → 算出的待测液浓度 **偏高**。
  - 改进：临近终点逐滴/半滴加入并在白色背景纸上比色；滴定前彻底排尽尖端气泡。
- **产率实验（Percent Yield）**：
  - 沉淀未完全烘干残留水分（Systematic）→ 实测质量偏大 → 产率**虚高（甚至 >100%）**；转移烧杯时挂壁残留（Systematic）→ 产率**偏低**。
- **气体摩尔质量 / 气体定律**：
  - 装置轻微漏气或未扣除饱和水蒸气压力（$P_{\text{dry}} = P_{\text{total}} - P_{\text{H}_2\text{O}}$）→ 需沿 $n = PV/RT$ 与 $M = m/n$ 严格推导对 $M$ 的方向影响。
- **分光光度计 / 平衡实验**：
  - 比色皿（cuvette）指纹或气泡（Systematic/Random）→ 吸光度读数偏高；空白样未归零（blanking）。

### 物理（`SPH3U` / `SPH4U`）
- **力学与能量守恒（Kinematics / Energy / Momentum）**：
  - 轨道/滑轮摩擦或空气阻力做负功（Systematic）→ 机械能转化为热能 → 实测末速度/末动能 **偏小**（$E_k < E_p$）。
  - 改进：改用低摩擦滑车/气垫导轨（air track），用光电门（photogate）或视频追踪软件替代手动秒表（消除 reaction-time random error）。
- **单摆 / 抛体运动**：
  - 单摆摆角过大破坏小角近似 $\sin\theta \approx \theta$（Systematic）→ 实测周期略偏大 → 反推重力加速度 $g$ **偏小**。
- **电学实验（Circuits）**：
  - 导线电阻、电源内阻或元件发热导致阻值升高（Systematic）→ 实测总电阻偏大 → 实测电流 **偏小**；非理想电压表/电流表接入导致轻微加载误差（loading effect）。
- **光学实验（Optics）**：
  - 读数视差（Parallax，Random）或忽略厚透镜中心偏移（Systematic）。

### 生物（`SBI3U` / `SBI4U`）
- **酶活性 / 渗透作用 / 光合呼吸**：
  - 水浴温度波动、样本生物个体差异/表面积不一、比色/气泡计数的主观判读（Random）；马铃薯块吸干表面水分力度不均（Random）；开放容器水分蒸发改变溶液浓度（Systematic）。
  - 改进：增加重复试验（multiple trials）取均值并报告标准差/范围，使用恒温水浴锅及数字传感器（O₂/CO₂ 传感器、分光光度计）替代肉眼估算。

## 3. 常用误差公式与防坑

- **Percent Error**（对比已知理论值）：$\frac{|\text{Experimental} - \text{Accepted}|}{\text{Accepted}} \times 100\%$ *(需要判断高低方向时保留正负号)*
- **Percent Yield**（化学产率）：$\frac{\text{Actual Yield}}{\text{Theoretical Yield}} \times 100\%$
- **Percent Difference**（对比两次实验值、无标准值时）：$\frac{|V_1 - V_2|}{(V_1 + V_2)/2} \times 100\%$

## 4. 有效数字、单位与图表红线

- **加减法**：保留到参与运算数据中**小数位数最少**的那一位。
- **乘除法**：保留到**有效数字位数最少**的位数；中间步骤多保留 1–2 位，仅末步统一修约。
- **特殊规则**：计数/单位换算常数视为**精确值**（无限有效数字）；**pH 对数规则（`SCH4U`）**：`[H+]` 的有效数字位数 = `pH` 的**小数位数**（如 `[H+] = 2.5 × 10⁻³ M` → `pH = 2.60`）。
- **图表要求**：描述性标题（`Effect of [IV] on [DV]`）、坐标轴含物理量与单位（IV 在 X 轴，DV 在 Y 轴）、4U 实验按要求标测量不确定度（`±`）/误差棒；用 Best-Fit Line/Curve 而非折线硬连，**算斜率必须取拟合线上的两个非原始数据点**。
