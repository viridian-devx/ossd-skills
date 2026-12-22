---
name: de-ai-style-editor
description: >-
  Rewrite stiff, generic, or AI-sounding Chinese and English prose by removing
  both AI vocabulary tells (AI味用词 / 高频套话 / 浮夸修饰 / 机械过渡) and AI
  structural patterns (AI味结构 / 三段式排比 / 不是…而是…二分句 / 加粗列表堆砌 /
  首尾空话 / 句长过于均匀) to improve clarity, specificity, and natural human
  readability. Includes a zero-dependency Python scanner script to audit text
  before and after editing. Distinct from ossd-voice-polisher (which teaches
  OSSD ESL Communication habits). Do NOT trigger for ghostwriting graded
  assignments from scratch, fabricating evidence, or evading AI detectors.
---

# 去 AI 味用词与结构编辑（ZH / EN）

面向**人类读者可读性与表达真实感**的双语编辑技能：不仅替换表面“高频 AI 词”，更优先拆掉机械化的**段落骨架、句式对称与假深度结构**。可搭配内置零依赖脚本 [scripts/scan_ai_tells.py](./scripts/scan_ai_tells.py) 做改前定位与改后对比。

> **与 `ossd-voice-polisher` 的分工**：
> - `de-ai-style-editor`（本技能）：**中英双语**、偏重**词法 + 篇章结构**深度去模板化（文章、报告、邮件、README、随笔、已有草稿）。
> - `ossd-voice-polisher`：聚焦 **OSSD 11–12 年级英文作业** 的翻译腔修正、学科文体规范与逐句学习型批注。

## 触发与边界

- **适用场景**：用户贴入自己已有或 AI 辅助起草的中/英文文本（文章、报告、说明文档、演讲稿、邮件、论文段落），希望去掉“AI 味 / 模板腔 / 机械结构”，让语言更像具体的人在清晰表达。
- **禁止场景**：
  - 不替用户从零代写需提交评分的作业；
  - 不以“绕过 AI 检测器 / 降检测率”为目标刻意塞错别字、口语病句或做无意义同义词洗稿；
  - 不编造原文没有的数据、经历、案例或引用。

## 工作流

### Step 1：量化扫描（文本较长或本地文件时推荐）
运行 [scripts/scan_ai_tells.py](./scripts/scan_ai_tells.py) 快速定位高危用词与结构信号（纯 Python 标准库，零外部依赖）：
- Windows：`python scripts/scan_ai_tells.py "path/to/draft.md"`
- macOS / Linux：`python3 scripts/scan_ai_tells.py "path/to/draft.md"`
- 标准输入 / 结构化输出：`... | python scripts/scan_ai_tells.py - --json`
- 改前/改后指标对比：`python scripts/scan_ai_tells.py --compare before.md after.md`
- 团队/课程自定义词表与门禁：`python scripts/scan_ai_tells.py draft.md --rules custom.json --max-tells 3`（超限返回退出码 `2`）

### Step 2：确认语言、文体与目标语气
1. 自动识别语言（`中文` / `英文` / `中英混排`）与文体（说明文档 / 报告 / 评论 / 邮件 / 学术草稿 / 故事）。
2. 默认采用 **自然直白（Clean & Direct）**：保留专业术语与全部事实，砍掉空话与装腔。若用户指定“偏学术克制”或“偏口语亲切”，按目标语气微调句子密度与人称。

### Step 3：两遍手术（先拆结构，再换词）
读取 [references/ai-tells-catalog.md](./references/ai-tells-catalog.md)，严格按顺序执行两遍编辑：

1. **第一遍：拆结构（Structural Surgery）** — 只换同义词不改骨架，依然一眼 AI：
   - 砍掉“万能宏大开头”与“总结升华尾段”，直接从核心判断或事实切入；
   - 打破机械对称：**三连排比（Rule of Three）**、等长段落、连续同构开头；
   - 拆掉 **`不是 X，而是 Y` / `not just X, it's Y`** 这类假深刻二分句；
   - 合并无必要的 **加粗小标题列表汤（Bold-lead bullet soup）** 为自然段落；
   - 拉开句长节奏（**Burstiness**）：用短句定调，用中长句补充条件与因果；
   - 删掉多余的“元叙事报幕”（如“下面我将从三个方面探讨”）。
2. **第二遍：洗用词（Lexical Cleanup）** — 清理浮夸词、机械过渡与虚词堆叠：
   - 用具体动词/事实替代 `赋能/抓手/闭环/ delve / tapestry / pivotal / testament` 等高频套词；
   - 删掉不承载逻辑的过渡与缓冲语（`值得注意的是/总而言之/不可否认/It is worth noting that`）；
   - 控制破折号（`—` / `——`）、感叹号与引号滥用；
   - 遇到“看起来深刻但其实没给任何证据”的空话，**不要编造细节**，保留克制表述并标注 `[需作者补充具体细节]`。

### Step 4：输出与复检
按以下 3 部分输出，清爽直接：
1. **AI 味诊断摘要**（3–5 条，优先点出最显眼的**结构问题**，再点出高频用词问题；若跑了脚本，附关键指标）。
2. **去 AI 味重写稿**（保留全部原始事实、数字、术语与核心立场）。
3. **关键修改对照（3–6 处典型示例）**：展示 `原结构/原句 → 改写后 → 删改了哪类 AI 模式`。

若执行了本地文件重写，可再次运行 `scan_ai_tells.py` 对比改前/改后命中数与句长变异系数（CV），确认真的去掉了结构与用词噪音。

## 输出前自检（Validation）
1. **结构确实变了**：不只是逐词替换，开头/段落划分/句长节奏/列表比例应明显更自然。
2. **事实与原意零失真**：核心结论、数字、代码标识、专有名词与引用完整保留，未凭空捏造新论据。
3. **未越界造假**：未刻意加入错别字、胡乱缩略或伪造口语错误来“骗检测器”。
