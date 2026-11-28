"""Rename CSV headers while preserving row values."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path


def rename_headers(headers: list[str], mappings: list[str]) -> list[str]:
    if len(headers) != len(set(headers)):
        raise ValueError("input contains duplicate column names")
    mapping: dict[str, str] = {}
    for item in mappings:
        if "=" not in item:
            raise ValueError(f"mapping must use OLD=NEW: {item!r}")
        old, new = item.split("=", 1)
        if not old or not new:
            raise ValueError(f"mapping names cannot be empty: {item!r}")
        if old in mapping:
            raise ValueError(f"column mapped more than once: {old!r}")
        mapping[old] = new
    missing = sorted(set(mapping) - set(headers))
    if missing:
        raise ValueError("unknown column(s): " + ", ".join(missing))
    result = [mapping.get(name, name) for name in headers]
    if len(result) != len(set(result)):
        raise ValueError("renaming would create duplicate column names")
    return result


def transform(source: Path, destination: Path, mappings: list[str], delimiter: str) -> None:
    if source.resolve() == destination.resolve():
        raise ValueError("input and output paths must be different")
    if len(delimiter) != 1:
        raise ValueError("delimiter must be exactly one character")
    with source.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, delimiter=delimiter, strict=True)
        try:
            headers = next(reader)
        except StopIteration:
            raise ValueError("input CSV is empty") from None
        new_headers = rename_headers(headers, mappings)
        rows: list[list[str]] = []
        for row_number, row in enumerate(reader, start=2):
            if len(row) != len(headers):
                raise ValueError(f"row {row_number} has {len(row)} fields; expected {len(headers)}")
            rows.append(row)
    with destination.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter=delimiter, lineterminator="\r\n")
        writer.writerow(new_headers)
        writer.writerows(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Rename CSV columns without changing row values.")
    parser.add_argument("input", type=Path, help="UTF-8 CSV input (UTF-8 BOM is accepted)")
    parser.add_argument("output", type=Path, help="Output CSV path; must differ from input")
    parser.add_argument("--map", dest="mappings", action="append", default=[], metavar="OLD=NEW", help="column rename (repeatable)")
    parser.add_argument("--delimiter", default=",", help="one-character field separator (default: comma)")
    args = parser.parse_args(argv)
    try:
        transform(args.input, args.output, args.mappings, args.delimiter)
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        print(f"csv-column-renamer: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
