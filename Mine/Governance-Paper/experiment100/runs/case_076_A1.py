import csv
from typing import Any, Iterator


def parse_csv(
    path: str,
    *,
    delimiter: str = ",",
    quotechar: str = '"',
    encoding: str = "utf-8",
    errors: str = "replace",
    skip_empty_rows: bool = True,
) -> tuple[list[str], list[dict[str, Any]]]:
    """
    Parse a CSV file into headers and row dicts.
    Malformed rows are skipped instead of raising.
  Returns (headers, rows).
    """
    headers: list[str] = []
    rows: list[dict[str, Any]] = []
    malformed_count = 0

    with open(path, newline="", encoding=encoding, errors=errors) as f:
        reader = csv.reader(
            f,
            delimiter=delimiter,
            quotechar=quotechar,
            strict=False,
        )

        try:
            headers = next(reader)
        except StopIteration:
            return [], []
        except csv.Error:
            return [], []

        headers = [h.strip() for h in headers]
        width = len(headers)

        for lineno, raw_row in enumerate(reader, start=2):
            try:
                if skip_empty_rows and (not raw_row or all(not cell.strip() for cell in raw_row)):
                    continue

                if len(raw_row) < width:
                    raw_row = raw_row + [""] * (width - len(raw_row))
                elif len(raw_row) > width:
                    raw_row = raw_row[: width - 1] + [delimiter.join(raw_row[width - 1 :])]

                rows.append(dict(zip(headers, raw_row)))

            except (csv.Error, ValueError, TypeError):
                malformed_count += 1
                continue

    return headers, rows


def parse_csv_rows(path: str, **kwargs: Any) -> Iterator[dict[str, Any]]:
    """Yield parsed rows one at a time; skips malformed rows."""
    _, rows = parse_csv(path, **kwargs)
    yield from rows
