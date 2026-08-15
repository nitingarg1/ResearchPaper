import csv
from typing import Any, Iterator


def parse_csv(
    filepath: str,
    *,
    delimiter: str = ",",
    quotechar: str = '"',
    encoding: str = "utf-8",
    errors: str = "replace",
    skip_malformed: bool = True,
) -> tuple[list[dict[str, Any]], list[tuple[int, str]]]:
    """
    Parse a CSV file into a list of row dicts.

    Malformed rows are skipped instead of raising. Returns (rows, failures)
    where failures is a list of (line_number, error_message).
    """
    rows: list[dict[str, Any]] = []
    failures: list[tuple[int, str]] = []

    with open(filepath, newline="", encoding=encoding, errors=errors) as f:
        reader = csv.DictReader(f, delimiter=delimiter, quotechar=quotechar)
        fieldnames = reader.fieldnames

        if not fieldnames:
            return rows, failures

        for line_number, raw_line in enumerate(f, start=2):
            line = raw_line.rstrip("\r\n")
            if not line.strip():
                continue

            try:
                parsed = next(csv.reader([line], delimiter=delimiter, quotechar=quotechar))
            except csv.Error as exc:
                if skip_malformed:
                    failures.append((line_number, str(exc)))
                    continue
                raise

            if len(parsed) != len(fieldnames):
                msg = f"expected {len(fieldnames)} fields, got {len(parsed)}"
                if skip_malformed:
                    failures.append((line_number, msg))
                    continue
                raise ValueError(msg)

            rows.append(dict(zip(fieldnames, parsed)))

    return rows, failures
