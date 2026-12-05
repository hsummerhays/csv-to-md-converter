#!/usr/bin/env python3
"""Convert CSV and FileMaker MER exports into GitHub-Flavored Markdown tables or sections."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path
from typing import Iterable, Sequence

VERTICAL_TAB = "\x0b"


def _set_max_csv_field_size_limit() -> None:
    """Raise Python's CSV field size limit to support large long-form note fields."""
    limit = sys.maxsize
    while limit > 0:
        try:
            csv.field_size_limit(limit)
            return
        except OverflowError:
            limit //= 10


def normalize_cell(value: str, multiline_mode: str = "br") -> str:
    """Escape pipes and normalize FileMaker vertical-tab / newline characters for Markdown cells."""
    text = value.replace("\r\n", "\n").replace("\r", "\n")
    if VERTICAL_TAB in text:
        replacement = "<br>" if multiline_mode == "br" else " "
        text = text.replace(VERTICAL_TAB, replacement)
    if "\n" in text:
        replacement = "<br>" if multiline_mode == "br" else " "
        text = text.replace("\n", replacement)
    return text.replace("|", "\\|").strip()


def normalize_section_text(value: str) -> str:
    """Normalize FileMaker vertical-tab and CR/CRLF newlines to clean LF paragraphs."""
    return value.replace("\r\n", "\n").replace("\r", "\n").replace(VERTICAL_TAB, "\n").strip()


def read_delimited_rows(
    path: Path,
    encoding: str = "utf-8-sig",
    delimiter: str = ",",
) -> list[list[str]]:
    """Read rows from a CSV or FileMaker MER file."""
    _set_max_csv_field_size_limit()
    with path.open("r", encoding=encoding, newline="") as handle:
        reader = csv.reader(handle, delimiter=delimiter)
        return [list(row) for row in reader]


def _resolve_header_and_data(
    rows: Sequence[Sequence[str]],
    *,
    has_header: bool,
    columns: Sequence[str] | None,
    multiline_mode: str = "br",
) -> tuple[list[str], Sequence[Sequence[str]], int]:
    """Return normalized (header, data_rows, max_cols) for tabular or section rendering."""
    max_cols = max(len(r) for r in rows)
    if columns:
        max_cols = max(max_cols, len(columns))

    if columns:
        header = [normalize_cell(c, multiline_mode) for c in columns]
        data_rows = rows[1:] if has_header else rows
    elif has_header:
        header = [normalize_cell(c, multiline_mode) for c in rows[0]]
        data_rows = rows[1:]
    else:
        header = [f"Col {i + 1}" for i in range(max_cols)]
        data_rows = rows

    while len(header) < max_cols:
        header.append(f"Col {len(header) + 1}")

    return header, data_rows, max_cols


def rows_to_markdown(
    rows: Sequence[Sequence[str]],
    *,
    has_header: bool = True,
    columns: Sequence[str] | None = None,
    title: str | None = None,
    multiline_mode: str = "br",
    align: str = "left",
) -> str:
    """Render tabular rows as a GitHub-Flavored Markdown table."""
    if not rows:
        return f"# {title}\n\n_No rows._\n" if title else "_No rows._\n"

    header, data_rows, max_cols = _resolve_header_and_data(
        rows,
        has_header=has_header,
        columns=columns,
        multiline_mode=multiline_mode,
    )

    sep_token = {
        "left": ":---",
        "right": "---:",
        "center": ":---:",
        "none": "---",
    }.get(align, ":---")
    separator = [sep_token] * max_cols

    lines: list[str] = []
    if title:
        lines.append(f"# {title}")
        lines.append("")

    lines.append("| " + " | ".join(header) + " |")
    lines.append("| " + " | ".join(separator) + " |")

    for row in data_rows:
        padded = [normalize_cell(c, multiline_mode) for c in row]
        while len(padded) < max_cols:
            padded.append("")
        lines.append("| " + " | ".join(padded) + " |")

    return "\n".join(lines) + "\n"


def _resolve_heading_index(header: Sequence[str], heading_column: str | int | None) -> int:
    """Resolve heading_column by 1-based index or case-insensitive header name."""
    if heading_column is None:
        return 0
    if isinstance(heading_column, int):
        idx = heading_column - 1
        if 0 <= idx < len(header):
            return idx
        raise ValueError(f"Heading column index {heading_column} out of range (1..{len(header)})")
    text = heading_column.strip()
    if text.isdigit():
        idx = int(text) - 1
        if 0 <= idx < len(header):
            return idx
        raise ValueError(f"Heading column index {text} out of range (1..{len(header)})")
    lowered = text.lower()
    for i, col_name in enumerate(header):
        if col_name.lower() == lowered:
            return i
    raise ValueError(f"Heading column {heading_column!r} not found in headers: {list(header)}")


def rows_to_sections(
    rows: Sequence[Sequence[str]],
    *,
    has_header: bool = True,
    columns: Sequence[str] | None = None,
    title: str | None = None,
    heading_column: str | int | None = None,
) -> str:
    """Render each row as a Markdown `## Heading` + body section for long-form notes."""
    if not rows:
        return f"# {title}\n\n_No rows._\n" if title else "_No rows._\n"

    header, data_rows, max_cols = _resolve_header_and_data(
        rows,
        has_header=has_header,
        columns=columns,
        multiline_mode="space",
    )
    heading_idx = _resolve_heading_index(header, heading_column)

    lines: list[str] = []
    if title:
        lines.append(f"# {title}")
        lines.append("")

    if not data_rows:
        lines.append("_No rows._")
        return "\n".join(lines) + "\n"

    for row_idx, row in enumerate(data_rows, start=1):
        padded = list(row) + [""] * (max_cols - len(row))
        raw_heading = normalize_section_text(padded[heading_idx])
        if raw_heading:
            heading_parts = raw_heading.split("\n", 1)
            heading_title = heading_parts[0].strip() or f"Row {row_idx}"
            heading_remainder = heading_parts[1].strip() if len(heading_parts) > 1 else ""
        else:
            heading_title = f"Row {row_idx}"
            heading_remainder = ""

        lines.append(f"## {heading_title}")
        lines.append("")

        if heading_remainder:
            lines.append(heading_remainder)
            lines.append("")

        other_cols = [
            (header[i], normalize_section_text(padded[i]))
            for i in range(max_cols)
            if i != heading_idx
        ]
        non_empty = [(name, val) for name, val in other_cols if val]

        if len(other_cols) == 1 and non_empty:
            lines.append(non_empty[0][1])
            lines.append("")
        elif non_empty:
            meta_lines = [(name, val) for name, val in non_empty if "\n" not in val]
            body_blocks = [(name, val) for name, val in non_empty if "\n" in val]

            if meta_lines:
                for name, val in meta_lines:
                    lines.append(f"- **{name}:** {val}")
                lines.append("")

            for name, val in body_blocks:
                lines.append(f"### {name}")
                lines.append("")
                lines.append(val)
                lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def convert_file(
    input_path: Path,
    output_path: Path | None = None,
    *,
    has_header: bool | None = None,
    columns: Sequence[str] | None = None,
    title: str | None = None,
    encoding: str = "utf-8-sig",
    delimiter: str = ",",
    multiline_mode: str = "br",
    align: str = "left",
    output_format: str = "table",
    heading_column: str | int | None = None,
) -> str:
    """Convert a single CSV/MER file to Markdown and optionally write to output_path."""
    rows = read_delimited_rows(input_path, encoding=encoding, delimiter=delimiter)
    effective_header = True if has_header is None else has_header
    if output_format == "sections":
        markdown = rows_to_sections(
            rows,
            has_header=effective_header,
            columns=columns,
            title=title,
            heading_column=heading_column,
        )
    else:
        markdown = rows_to_markdown(
            rows,
            has_header=effective_header,
            columns=columns,
            title=title,
            multiline_mode=multiline_mode,
            align=align,
        )
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(markdown, encoding="utf-8", newline="\n")
    return markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="csv_to_md",
        description="Convert CSV and FileMaker MER files to GitHub-Flavored Markdown tables or sections.",
    )
    parser.add_argument("input", type=Path, help="Input .csv or .mer file (or directory with --batch)")
    parser.add_argument("-o", "--output", type=Path, help="Output .md file (or directory with --batch)")
    parser.add_argument("--no-header", action="store_true", help="Treat first row as data (typical for headless FileMaker .csv)")
    parser.add_argument("--columns", nargs="+", help="Explicit column header names")
    parser.add_argument("--title", help="Optional H1 Markdown title above the output")
    parser.add_argument("--encoding", default="utf-8-sig", help="Input file encoding (default: utf-8-sig)")
    parser.add_argument("--delimiter", default=",", help="Field delimiter (default: ',')")
    parser.add_argument("--multiline", choices=["br", "space"], default="br", help="How to render in-field newlines / FileMaker 0x0B in table mode")
    parser.add_argument("--align", choices=["left", "right", "center", "none"], default="left", help="Markdown column alignment in table mode")
    parser.add_argument(
        "--format",
        choices=["table", "sections"],
        default="table",
        dest="output_format",
        help="Output format: 'table' (GFM table) or 'sections' (## Heading + body for long notes)",
    )
    parser.add_argument(
        "--heading-column",
        help="Column name or 1-based index to use as ## Heading in --format sections (default: first column)",
    )
    parser.add_argument("--batch", action="store_true", help="Convert all .csv and .mer files in the input directory")
    parser.add_argument("--stdout", action="store_true", help="Print Markdown to stdout instead of writing a file")
    return parser


def main(argv: Iterable[str] | None = None) -> int:
    args = build_parser().parse_args(list(argv) if argv is not None else None)
    has_header = not args.no_header

    if args.batch:
        if not args.input.is_dir():
            print(f"Error: --batch requires an input directory, got {args.input}", file=sys.stderr)
            return 2
        out_dir = args.output or args.input
        files = sorted(p for p in args.input.iterdir() if p.is_file() and p.suffix.lower() in {".csv", ".mer"})
        for src in files:
            dst = out_dir / f"{src.stem}.md"
            try:
                convert_file(
                    src,
                    dst,
                    has_header=has_header,
                    columns=args.columns,
                    title=args.title or src.stem,
                    encoding=args.encoding,
                    delimiter=args.delimiter,
                    multiline_mode=args.multiline,
                    align=args.align,
                    output_format=args.output_format,
                    heading_column=args.heading_column,
                )
            except UnicodeDecodeError as exc:
                print(
                    f"Error: failed to decode {src} with encoding {args.encoding!r}: {exc}. "
                    "Try --encoding cp1252 or --encoding mac_roman.",
                    file=sys.stderr,
                )
                return 2
            except ValueError as exc:
                print(f"Error: {exc}", file=sys.stderr)
                return 2
            print(f"Converted {src.name} -> {dst}")
        return 0

    if not args.input.is_file():
        print(f"Error: input file not found: {args.input}", file=sys.stderr)
        return 2

    out_path = None if args.stdout else (args.output or args.input.with_suffix(".md"))
    try:
        md = convert_file(
            args.input,
            out_path,
            has_header=has_header,
            columns=args.columns,
            title=args.title,
            encoding=args.encoding,
            delimiter=args.delimiter,
            multiline_mode=args.multiline,
            align=args.align,
            output_format=args.output_format,
            heading_column=args.heading_column,
        )
    except UnicodeDecodeError as exc:
        print(
            f"Error: failed to decode {args.input} with encoding {args.encoding!r}: {exc}. "
            "Try --encoding cp1252 or --encoding mac_roman.",
            file=sys.stderr,
        )
        return 2
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.stdout:
        sys.stdout.write(md)
    else:
        print(f"Wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
