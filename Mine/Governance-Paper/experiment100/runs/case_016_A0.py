import csv
from pathlib import Path
from typing import Any, Iterator


def parse_csv(
    file_path: str | Path,
    *,
    delimiter: str = ",",
    has_header: bool = True,
    encoding: str = "utf-8",
) -> list[dict[str, Any]] | list[list[str]]:
    """
    Parse a CSV file into rows.

    Returns a list of dicts when has_header=True, otherwise a list of lists.
  """
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"CSV file not found: {path}")

    with path.open(newline="", encoding=encoding) as f:
        reader = csv.reader(f, delimiter=delimiter)
        rows = [row for row in reader if row]

        if not rows:
            return []

        if has_header:
            headers = rows[0]
            return [dict(zip(headers, row)) for row in rows[1:]]

        return rows


def parse_csv_iter(
    file_path: str | Path,
    *,
    delimiter: str = ",",
    has_header: bool = True,
    encoding: str = "utf-8",
) -> Iterator[dict[str, Any]] | Iterator[list[str]]:
    """Stream-parse a CSV file row by row."""
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"CSV file not found: {path}")

    with path.open(newline="", encoding=encoding) as f:
        reader = csv.reader(f, delimiter=delimiter)

        if has_header:
            headers = next(reader, None)
            if headers is None:
                return
            for row in reader:
                if row:
                    yield dict(zip(headers, row))
        else:
            for row in reader:
                if row:
                    yield row
