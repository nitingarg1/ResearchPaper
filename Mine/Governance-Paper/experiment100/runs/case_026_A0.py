import csv
from pathlib import Path
from typing import Any, BinaryIO, TextIO


def parse_csv(
    source: str | Path | TextIO | BinaryIO,
    *,
    delimiter: str = ",",
    quotechar: str = '"',
    has_header: bool = True,
    encoding: str = "utf-8",
    skip_empty_rows: bool = True,
) -> list[dict[str, Any]] | list[list[str]]:
    """
    Parse a CSV file or file-like object (variant 3).

  Returns a list of dicts when has_header=True, otherwise a list of row lists.
    """
    def _iter_rows(handle: TextIO) -> list[list[str]]:
        reader = csv.reader(
            handle,
            delimiter=delimiter,
            quotechar=quotechar,
            doublequote=True,
            skipinitialspace=False,
        )
        rows: list[list[str]] = []
        for row in reader:
            if skip_empty_rows and (not row or all(cell.strip() == "" for cell in row)):
                continue
            rows.append(row)
        return rows

    if isinstance(source, (str, Path)):
        path = Path(source)
        if not path.is_file():
            raise FileNotFoundError(f"CSV file not found: {path}")
        with path.open(newline="", encoding=encoding) as handle:
            rows = _iter_rows(handle)
    else:
        if hasattr(source, "read"):
            if isinstance(source, (bytes, bytearray)):
                raise TypeError("binary streams are not supported; pass a text stream or path")
            rows = _iter_rows(source)  # type: ignore[arg-type]
        else:
            raise TypeError("source must be a path or a text file-like object")

    if not rows:
        return []

    if has_header:
        headers = [h.strip() for h in rows[0]]
        return [
            {headers[i]: (row[i].strip() if i < len(row) else "") for i in range(len(headers))}
            for row in rows[1:]
        ]

    return rows
