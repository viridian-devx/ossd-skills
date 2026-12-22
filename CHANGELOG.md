# Changelog

All notable changes to `ossd-skills` are documented in this file. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [2.0.0] - 2026-12-22

### Added
- **Repository Infrastructure**: Added `skills-manifest.json`, `scripts/verify_suite.py`, GitHub Actions CI matrix (`.github/workflows/ci.yml` for Ubuntu/Windows × Python 3.11/3.12), `CONTRIBUTING.md`, and `CHANGELOG.md`.
- **`de-ai-style-editor` v2**: Upgraded `scan_ai_tells.py` with `--compare` before/after diff mode, `--rules` custom JSON vocabulary/regex extension, `--max-tells` CI exit-code gate (`2`), frontmatter/code-fence/URL masking, hedge-stacking detection, and per-1k-unit signal density.
- **`ossd-framework-distiller` v2**: Upgraded `extract_material.py` with `--json` structured metadata (including SHA-256 prefix & exact reduction %), `--strip-pattern` custom watermark regexes, `--fail-on-warning` exit-code gate, encrypted PDF error handling, and Markdown table/bullet formatting for HTML, DOCX, and PPTX.
- **Concrete Examples**: Added `examples/zh-en-before-after.md` (`de-ai-style-editor`), `examples/sch4u-calorimetry-error-review.md` (`ossd-lab-error-analyst`), and `examples/eng4u-pregrade-snapshot.md` (`ossd-rubric-pregrader`).
- **Expanded Tests**: Added PDF extraction warning test, JSON/watermark/table tests, `--compare`/`--rules`/`--max-tells` scanner tests, and manifest parity verification.
- **Comprehensive Bilingual README**: Expanded routing matrix, per-skill trigger prompts, CLI flags & exit codes, enterprise installation guide, FAQ, and academic integrity policy.

## [1.2.0] - 2026-12-22

### Added
- Added bilingual **`de-ai-style-editor`** skill with zero-dependency `scan_ai_tells.py` and `tests/test_scan_ai_tells.py`.
- Added mutual cross-skill routing note between `ossd-voice-polisher` and `de-ai-style-editor`.

## [1.1.0] - 2026-12-22

### Added
- Renamed repository from `ossd-framework-distiller` to unified **`ossd-skills`** monorepo under `skills/`.
- Added and optimized 4 skills: `ossd-quiz-trap-trainer`, `ossd-lab-error-analyst`, `ossd-voice-polisher`, and `ossd-rubric-pregrader`.
- Added `tests/test_skills_integrity.py` for automated frontmatter, relative link, and cross-skill reference validation.

## [1.0.0] - 2026-12-22

### Added
- Initial release of **`ossd-framework-distiller`** with KTCA/KICA guides, 6-subject profiles, standardized output card template, `extract_material.py`, sample output, and unit tests.
