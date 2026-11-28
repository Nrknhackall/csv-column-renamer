# CSV Column Renamer

Rename selected CSV header fields while copying row values to a separate output file. The tool uses only Python's standard library and never edits the source file.

## Requirements

- Python 3.11 or later
- No dependencies or network access

## Usage

```powershell
py csv_column_renamer.py input.csv output.csv --map old_name=new_name
py csv_column_renamer.py input.tsv output.tsv --delimiter "`t" --map old=new
py csv_column_renamer.py input.csv output.csv --map first=given --map last=family
```

Input is UTF-8 (an optional UTF-8 BOM is accepted). Delimiter is one character and defaults to comma. The command rejects duplicate source/result headers, unknown source names, malformed rows, empty files, and identical input/output paths before creating output. Rows are buffered until input validation succeeds.

## Tests

```powershell
py -3.12 -m unittest discover -s tests -v
py -3.11 -m unittest discover -s tests -v
```
