import csv
import tempfile
import unittest
from pathlib import Path

from csv_column_renamer import rename_headers, transform


class HeaderTests(unittest.TestCase):
    def test_renames_selected_headers(self):
        self.assertEqual(rename_headers(["first", "age"], ["first=given"]), ["given", "age"])

    def test_allows_multiple_mappings(self):
        self.assertEqual(rename_headers(["a", "b"], ["a=x", "b=y"]), ["x", "y"])

    def test_missing_old_name_fails(self):
        with self.assertRaisesRegex(ValueError, "unknown column"):
            rename_headers(["a"], ["b=x"])

    def test_duplicate_source_headers_fail(self):
        with self.assertRaisesRegex(ValueError, "duplicate column"):
            rename_headers(["a", "a"], [])

    def test_result_collision_fails(self):
        with self.assertRaisesRegex(ValueError, "duplicate column"):
            rename_headers(["a", "b"], ["a=b"])

    def test_duplicate_mapping_fails(self):
        with self.assertRaisesRegex(ValueError, "more than once"):
            rename_headers(["a"], ["a=x", "a=y"])

    def test_invalid_mapping_fails(self):
        with self.assertRaisesRegex(ValueError, "OLD=NEW"):
            rename_headers(["a"], ["a"])


class TransformTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.source = self.root / "input.csv"
        self.output = self.root / "output.csv"

    def tearDown(self):
        self.temp.cleanup()

    def test_rows_and_quoted_commas_preserved(self):
        self.source.write_text('name,note\nAda,"hello, world"\n', encoding="utf-8")
        transform(self.source, self.output, ["name=person"], ",")
        with self.output.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(list(csv.reader(stream)), [["person", "note"], ["Ada", "hello, world"]])

    def test_semicolon_delimiter(self):
        self.source.write_text("a;b\n1;2\n", encoding="utf-8")
        transform(self.source, self.output, ["b=second"], ";")
        self.assertEqual(self.output.read_bytes(), b"a;second\r\n1;2\r\n")

    def test_utf8_bom_accepted(self):
        self.source.write_bytes("\ufeffa\n1\n".encode("utf-8"))
        transform(self.source, self.output, [], ",")
        self.assertEqual(self.output.read_bytes(), b"a\r\n1\r\n")

    def test_wrong_row_width_does_not_create_output(self):
        self.source.write_text("a,b\n1\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "row 2"):
            transform(self.source, self.output, [], ",")
        self.assertFalse(self.output.exists())

    def test_empty_file_fails(self):
        self.source.write_text("", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "empty"):
            transform(self.source, self.output, [], ",")

    def test_same_path_fails(self):
        self.source.write_text("a\n1\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "different"):
            transform(self.source, self.source, ["a=b"], ",")


if __name__ == "__main__":
    unittest.main()
