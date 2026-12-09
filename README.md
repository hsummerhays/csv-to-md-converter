# CSV to Markdown Converter

[![CI](https://github.com/hsummerhays/csv-to-md-converter/actions/workflows/ci.yml/badge.svg)](https://github.com/hsummerhays/csv-to-md-converter/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/hsummerhays/csv-to-md-converter)](https://github.com/hsummerhays/csv-to-md-converter/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)

Zero-dependency Python CLI for converting `.csv` files into GitHub-Flavored Markdown tables or structured `## Heading` + body sections for long-form text and notes (ideal for AI tools like NotebookLM).

## Features
- **Two output formats (`--format`)**:
  - `table` (default): GitHub-Flavored Markdown table with escaped `|` characters, configurable `--align` (`left`, `right`, `center`, `none`), and `--multiline` (`br` or `space`).
  - `sections`: Renders each row as a `## Heading` + body section (with optional `--heading-column` by name or 1-based index), turning in-field line breaks into clean paragraphs without `<br>` tags.
- **Robust CSV parsing**: Supports UTF-8 BOM (`utf-8-sig`), custom `--encoding` and `--delimiter`, large fields (> 128 KB), and headerless CSVs (`--no-header` / `--columns`).
- **Single-file or batch mode**: Convert one file, print to `--stdout`, or convert a directory of `.csv` (and `.mer`) files with `--batch`.

## Installation

Run directly with Python 3.10+ (zero external dependencies):

```bash
git clone https://github.com/hsummerhays/csv-to-md-converter.git
cd csv-to-md-converter
python csv_to_md.py --help
```

Or install as a local CLI command (`csv-to-md`):

```bash
pip install .
csv-to-md --help
```

## Usage

```bash
# Convert a CSV file to a Markdown table (uses row 1 as headers)
python csv_to_md.py data.csv

# Convert long-form CSV notes to ## Heading + body sections (e.g., for NotebookLM)
python csv_to_md.py notes.csv --format sections --heading-column Title

# Convert a Windows-1252 CSV export (with spaces in filename) to sections
python csv_to_md.py "My Notes 2026.csv" --format sections --encoding cp1252

# Convert a headerless CSV with custom column names
python csv_to_md.py export.csv --no-header --columns ID Company Total -o report.md

# Batch convert a folder of CSV files
python csv_to_md.py ./exports --batch -o ./markdown
```

## Tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).

---

> **Note on FileMaker exports:** This tool also supports FileMaker `.mer` and `.csv` exports out of the box—converting FileMaker's `0x0B` vertical-tab in-field line breaks (`<br>` or space in `table` mode, clean newlines in `sections` mode), handling headerless FileMaker `.csv` exports via `--no-header` / `--columns`, and supporting legacy encodings like `--encoding cp1252` or `mac_roman`.
