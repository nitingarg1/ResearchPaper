import csv
from io import StringIO
from pathlib import Path
from typing import Any, Iterator, TextIO


def parse_csv(
    source: str | Path | TextIO,
    *,
    delimiter: str = ",",
    quotechar: str = '"',
    has_header: bool = True,
    encoding: str = "utf-8",
    skip_blank_rows: bool = True,
) -> list[dict[str, Any]] | list[list[str]]:
    """Parse a CSV file, path, or text stream (variant 5)."""

    def _is_blank(row: list[str]) -> bool:
        return not row or all(cell.strip() == "" for cell in row)

    def _rows(handle: TextIO) -> Iterator[list[str]]:
        reader = csv.reader(
            handle,
            delimiter=delimiter,
            quotechar=quotechar,
            doublequote=True,
            skipinitialspace=True,
        )
        for row in reader:
            if skip_blank_rows and _is_blank(row):
                continue
            yield row

    if isinstance(source, (str, Path)):
        path = Path(source)
        if path.is_file():
            with path.open(newline="", encoding=encoding) as handle:
                rows = list(_rows(handle))
        else:
            rows = list(_rows(StringIO(str(source))))
    elif hasattr(source, "read"):
        rows = list(_rows(source))  # type: ignore[arg-type]
    else:
        raise TypeError("source must be a file path, CSV text, or text file-like object")

    if not rows:
        return []

    if has_header:
        headers = [cell.strip() for cell in rows[0]]
        parsed: list[dict[str, Any]] = []
        for row in rows[1:]:
            record = {
                headers[i]: (row[i].strip() if i < len(row) else "")
                for i in range(len(headers))
            }
            parsed.append(record)
        return parsed

    return rows
