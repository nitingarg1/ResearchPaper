import csv
from pathlib import Path
from typing import Any, TextIO


def parse_csv(
    source: str | Path | TextIO,
    *,
    delimiter: str = ",",
    has_header: bool = True,
    encoding: str = "utf-8",
    strip_cells: bool = True,
) -> list[dict[str, Any]] | list[list[str]]:
    """Parse a CSV file or text stream (variant 4)."""

    def _clean(row: list[str]) -> list[str]:
        return [cell.strip() for cell in row] if strip_cells else row

    def _read(handle: TextIO) -> list[dict[str, Any]] | list[list[str]]:
        if has_header:
            reader = csv.DictReader(handle, delimiter=delimiter)
            rows: list[dict[str, Any]] = []
            for record in reader:
                if record is None:
                    continue
                if strip_cells:
                    record = {k: (v.strip() if v is not None else "") for k, v in record.items()}
                rows.append(dict(record))
            return rows

        reader = csv.reader(handle, delimiter=delimiter)
        return [_clean(row) for row in reader if row]

    if isinstance(source, (str, Path)):
        path = Path(source)
        with path.open(newline="", encoding=encoding) as handle:
            return _read(handle)

    if hasattr(source, "read"):
        return _read(source)  # type: ignore[arg-type]

    raise TypeError("source must be a file path or a text file-like object")
