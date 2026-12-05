# CSV to Markdown Converter

Zero-dependency Python CLI for converting standard `.csv` and FileMaker `.mer` / `.csv` exports into GitHub-Flavored Markdown tables or structured `## Heading` + body sections for long-form notes (ideal for NotebookLM).

## Features
- **FileMaker `.mer` & `.csv` support**: Handles FileMaker's `0x0B` vertical-tab in-field line breaks (`<br>` or space in table mode, clean newlines in sections mode), UTF-8 BOM (`utf-8-sig`), large note fields (> 128 KB), and headless FileMaker `.csv` files (`--no-header` / `--columns`).
- **Two output formats (`--format`)**:
  - `table` (default): GitHub-Flavored Markdown table with escaped `|` characters and configurable `--align` / `--multiline`.
  - `sections`: Renders each row as a `## Heading` + body section (with optional `--heading-column` by name or 1-based index), turning `0x0B` into clean paragraphs without `<br>` tags.
- **Single-file or batch mode**: Convert one file, print to `--stdout`, or convert a directory of `.csv`/`.mer` files with `--batch`.

## Usage

```bash
# Convert a FileMaker .mer export to a Markdown table (uses row 1 as headers)
python csv_to_md.py export.mer

# Convert long-form notes to ## Heading + body sections (e.g., for NotebookLM)
python csv_to_md.py notes.mer --format sections --heading-column Title

# Convert a legacy Windows-1252 FileMaker .csv export to sections
python csv_to_md.py notes.csv --format sections --encoding cp1252

# Convert a headless FileMaker .csv export with custom column names
python csv_to_md.py export.csv --no-header --columns ID Company Total -o report.md

# Batch convert a folder of .csv and .mer files
python csv_to_md.py ./exports --batch -o ./markdown
```

## Tests

```bash
python -m unittest discover -s tests -v
```
