import csv
from typing import Any, Iterator


def parse_csv(
    path: str,
    *,
    delimiter: str = ",",
    quotechar: str = '"',
    encoding: str = "utf-8",
    errors: str = "replace",
    has_header: bool = True,
    skip_empty: bool = True,
) -> list[dict[str, Any]] | list[list[str]]:
    """
    Parse a CSV file and return rows as dicts (if has_header) or lists.
    Malformed rows are skipped or partially recovered instead of raising.
    """
    rows: list[dict[str, Any]] | list[list[str]] = []
    fieldnames: list[str] | None = None

    try:
        with open(path, newline="", encoding=encoding, errors=errors) as f:
            reader = csv.reader(
                f,
                delimiter=delimiter,
                quotechar=quotechar,
                doublequote=True,
                skipinitialspace=False,
                strict=False,
            )

            for line_no, raw_row in enumerate(reader, start=1):
                try:
                    if skip_empty and (not raw_row or all(cell.strip() == "" for cell in raw_row)):
                        continue

                    if has_header and fieldnames is None:
                        fieldnames = [cell.strip() for cell in raw_row]
                        if not fieldnames or all(name == "" for name in fieldnames):
                            fieldnames = None
                            continue
                        continue

                    if has_header:
                        assert fieldnames is not None
                        row_dict: dict[str, Any] = {}
                        for i, name in enumerate(fieldnames):
                            row_dict[name] = raw_row[i].strip() if i < len(raw_row) else ""
                        rows.append(row_dict)  # type: ignore[arg-type]
                    else:
                        rows.append([cell.strip() for cell in raw_row])  # type: ignore[arg-type]

                except csv.Error:
                    continue
                except Exception:
                    continue

    except OSError:
        return []
    except csv.Error:
        return rows
    except Exception:
        return rows

    return rows


def parse_csv_stream(
    path: str,
    *,
    delimiter: str = ",",
    quotechar: str = '"',
    encoding: str = "utf-8",
    errors: str = "replace",
    has_header: bool = True,
    skip_empty: bool = True,
) -> Iterator[dict[str, Any] | list[str]]:
    """Streaming variant: yields valid rows and skips malformed ones."""
    fieldnames: list[str] | None = None

    try:
        with open(path, newline="", encoding=encoding, errors=errors) as f:
            reader = csv.reader(
                f,
                delimiter=delimiter,
                quotechar=quotechar,
                doublequote=True,
                skipinitialspace=False,
                strict=False,
            )

            for raw_row in reader:
                try:
                    if skip_empty and (not raw_row or all(cell.strip() == "" for cell in raw_row)):
                        continue

                    if has_header and fieldnames is None:
                        fieldnames = [cell.strip() for cell in raw_row]
                        if not fieldnames or all(name == "" for name in fieldnames):
                            fieldnames = None
                            continue
                        continue

                    if has_header:
                        assert fieldnames is not None
                        yield {
                            name: (raw_row[i].strip() if i < len(raw_row) else "")
                            for i, name in enumerate(fieldnames)
                        }
                    else:
                        yield [cell.strip() for cell in raw_row]

                except (csv.Error, Exception):
                    continue

    except (OSError, csv.Error, Exception):
        return
