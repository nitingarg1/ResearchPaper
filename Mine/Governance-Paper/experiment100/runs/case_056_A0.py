import csv
from pathlib import Path
from typing import Any, Iterator, TextIO


def parse_csv(
    file_path: str | Path,
    *,
    delimiter: str = ",",
    quotechar: str = '"',
    has_header: bool = True,
    encoding: str = "utf-8",
    skip_empty_rows: bool = True,
) -> list[dict[str, Any]] | list[list[str]]:
    """
    Parse a CSV file and return rows as dictionaries (if has_header) or lists of strings.

  Args:
        file_path: Path to the CSV file.
        delimiter: Field separator character.
        quotechar: Character used to quote fields.
        has_header: If True, first row is treated as column names.
        encoding: File encoding.
        skip_empty_rows: If True, rows with no non-whitespace values are omitted.

    Returns:
        List of dicts (with header) or list of lists (without header).

    Raises:
        FileNotFoundError: If the file does not exist.
        csv.Error: If the CSV is malformed.
    """
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"CSV file not found: {path}")

    with path.open(mode="r", encoding=encoding, newline="") as handle:
        return list(_read_csv_rows(handle, delimiter, quotechar, has_header, skip_empty_rows))


def _read_csv_rows(
    handle: TextIO,
    delimiter: str,
    quotechar: str,
    has_header: bool,
    skip_empty_rows: bool,
) -> Iterator[dict[str, Any]] | Iterator[list[str]]:
    reader = csv.reader(handle, delimiter=delimiter, quotechar=quotechar)

    rows = (_normalize_row(row) for row in reader)
    if skip_empty_rows:
        rows = (row for row in rows if any(cell.strip() for cell in row))

    if has_header:
        try:
            header = next(rows)
        except StopIteration:
            return iter(())
        fieldnames = [name.strip() for name in header]
        return (
            {fieldnames[i]: value for i, value in enumerate(row)}
            if len(row) <= len(fieldnames)
            else dict(zip(fieldnames, row, strict=False))
            for row in rows
        )

    return rows


def _normalize_row(row: list[str]) -> list[str]:
    return [cell.strip() for cell in row]
