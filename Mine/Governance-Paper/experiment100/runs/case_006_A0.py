import csv
from pathlib import Path
from typing import Any


def parse_csv(
    file_path: str | Path,
    *,
    delimiter: str = ",",
    has_header: bool = True,
    encoding: str = "utf-8",
) -> list[dict[str, Any]] | list[list[str]]:
    """
    Parse a CSV file and return its contents.

    If has_header is True, returns a list of dicts keyed by header names.
    Otherwise, returns a list of rows, each row being a list of strings.
    """
    path = Path(file_path)

    with path.open(newline="", encoding=encoding) as csv_file:
        reader = csv.reader(csv_file, delimiter=delimiter)

        if has_header:
            header = next(reader, None)
            if header is None:
                return []
            return [dict(zip(header, row)) for row in reader]

        return [row for row in reader]
