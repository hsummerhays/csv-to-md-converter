import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from csv_to_md import convert_file, main, normalize_cell, normalize_section_text, rows_to_markdown, rows_to_sections


class CsvToMdTests(unittest.TestCase):
    def test_normalize_cell_escapes_pipes_and_filemaker_vertical_tabs(self):
        self.assertEqual(normalize_cell("a|b\x0bc\nd"), "a\\|b<br>c<br>d")
        self.assertEqual(normalize_cell("a|b\x0bc", multiline_mode="space"), "a\\|b c")

    def test_normalize_section_text_converts_vertical_tabs_to_newlines(self):
        self.assertEqual(normalize_section_text("Line1\x0bLine2\r\nLine3\rLine4"), "Line1\nLine2\nLine3\nLine4")

    def test_mer_with_header_to_markdown(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "sample.mer"
            dst = Path(tmp) / "sample.md"
            src.write_text('Name,Notes\n"Alice","Line1\x0bLine2"\n', encoding="utf-8")

            md = convert_file(src, dst)
            self.assertIn("| Name | Notes |", md)
            self.assertIn("| :--- | :--- |", md)
            self.assertIn("| Alice | Line1<br>Line2 |", md)
            self.assertEqual(dst.read_text(encoding="utf-8"), md)

    def test_headless_filemaker_csv_with_no_header(self):
        rows = [["1001", "Acme"], ["1002", "Beta"]]
        md = rows_to_markdown(rows, has_header=False)
        self.assertIn("| Col 1 | Col 2 |", md)
        self.assertIn("| 1001 | Acme |", md)

    def test_explicit_columns_with_no_header(self):
        rows = [["1001", "Acme"]]
        md = rows_to_markdown(rows, has_header=False, columns=["ID", "Company"])
        self.assertIn("| ID | Company |", md)
        self.assertIn("| 1001 | Acme |", md)

    def test_sections_two_columns_clean_paragraphs(self):
        rows = [
            ["Title", "Notes"],
            ["Project Kickoff", "First paragraph\x0bSecond paragraph"],
            ["", "Untitled body"],
        ]
        md = rows_to_sections(rows, title="My Notes")
        self.assertIn("# My Notes\n\n## Project Kickoff\n\nFirst paragraph\nSecond paragraph", md)
        self.assertIn("## Row 2\n\nUntitled body", md)
        self.assertNotIn("<br>", md)

    def test_sections_multiple_columns_and_heading_column_selection(self):
        rows = [
            ["Date", "Title", "Body"],
            ["2026-12-05", "Architecture Note", "Line A\x0bLine B"],
        ]
        md_by_name = rows_to_sections(rows, heading_column="title")
        self.assertIn("## Architecture Note", md_by_name)
        self.assertIn("- **Date:** 2026-12-05", md_by_name)
        self.assertIn("### Body\n\nLine A\nLine B", md_by_name)

        md_by_index = rows_to_sections(rows, heading_column="2")
        self.assertEqual(md_by_name, md_by_index)

    def test_large_note_field_exceeding_default_csv_limit(self):
        big_body = "x" * 200_000
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "large.mer"
            src.write_text(f'Title,Notes\n"Big Note","{big_body}"\n', encoding="utf-8")
            md = convert_file(src, output_format="sections")
            self.assertIn("## Big Note", md)
            self.assertIn(big_body, md)

    def test_cli_sections_stdout_and_error_handling(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "notes.mer"
            src.write_text('Date,Title,Body\n"2026-01-01","Note 1","Para 1\x0bPara 2"\n', encoding="utf-8")

            out_buf = io.StringIO()
            with redirect_stdout(out_buf):
                rc = main([str(src), "--format", "sections", "--heading-column", "Title", "--stdout"])
            self.assertEqual(rc, 0)
            self.assertIn("## Note 1", out_buf.getvalue())
            self.assertIn("Para 1\nPara 2", out_buf.getvalue())

            err_buf = io.StringIO()
            with redirect_stderr(err_buf):
                rc_bad = main([str(src), "--format", "sections", "--heading-column", "MissingCol", "--stdout"])
            self.assertEqual(rc_bad, 2)
            self.assertIn("not found in headers", err_buf.getvalue())


if __name__ == "__main__":
    unittest.main()
