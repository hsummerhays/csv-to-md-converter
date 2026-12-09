# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.0] - 2026-12-09

### Added
- `--format sections` and `--heading-column` options in [csv_to_md.py](csv_to_md.py) to render each row as a `## Heading` + body section with clean `0x0B` paragraph breaks for long-form notes and NotebookLM.
- Automatic CSV field size limit expansion to support large note fields (> 128 KB), plus helpful decode error hints for `--encoding cp1252` / `mac_roman`.
- Initial `csv_to_md.py` CLI supporting `.csv` and FileMaker `.mer` exports, `0x0B` vertical-tab normalization, `--no-header` / `--columns`, and `--batch` directory conversion.
- Unit tests in [tests/test_csv_to_md.py](tests/test_csv_to_md.py).
- Packaging ([pyproject.toml](pyproject.toml)), [LICENSE](LICENSE) (MIT), [.editorconfig](.editorconfig), and GitHub Actions CI & Release workflows.
