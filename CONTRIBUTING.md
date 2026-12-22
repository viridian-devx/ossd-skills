# Contributing to `ossd-skills`

感谢参与维护 `ossd-skills`。为保持套件的一致性、准确性与学术诚信边界，提交新技能或改进前请遵循以下规范。

## 1. 目录与命名规范

- 每个 Skill 独立放在 `skills/<skill-name>/` 下，`skill-name` 使用全小写短横线命名（kebab-case）。
- 必须包含 `SKILL.md`，其 YAML frontmatter 须包含：
  - `name`: 与目录名完全一致；
  - `description`: 以第三人称清晰描述 **做什么、何时触发、何时不要触发**（可包含中英文高频关键词）。
- 较长的详细指南放入 `references/`，固定输出格式放入 `templates/`，可复现示例放入 `examples/`，可执行工具放入 `scripts/`。
- `SKILL.md` 内引用本地文件统一使用相对链接（如 `[references/guide.md](./references/guide.md)`）。

## 2. 质量与诚信红线

- **不编造权重、数据或引文**：OSSD 各校 KTCA/KICA 维度权重不同，除非用户提供 Course Outline / Rubric，否则严禁默认写成 `25%/25%/25%/25%`。
- **不代写计分作业、不绕过 AI 检测**：所有技能均定位为“降噪提纯 / 诊断教练 / 提交前质检”，不得承诺代写或洗稿绕过检测。
- **跨平台兼容**：任何 Python 脚本需在 Windows 与 macOS/Linux 上正常运行，控制台输出需处理 UTF-8 编码。

## 3. 提交前验证清单

1. 若新增或调整了技能目录、参考资料、脚本或示例，同步更新根目录的 `skills-manifest.json` 和 `README.md`。
2. 为新增 Python 脚本补充 `tests/test_<name>.py` 单元测试（优先使用标准库 `unittest`）。
3. 运行一键自检并确保全绿：

```bash
python scripts/verify_suite.py
```

4. 提交 Pull Request，CI 会在 Ubuntu 和 Windows（Python 3.11 / 3.12）上自动复核。
