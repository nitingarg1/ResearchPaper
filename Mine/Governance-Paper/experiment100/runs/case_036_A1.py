import csv
from pathlib import Path
from typing import Any


def parse_csv(
    file_path: str | Path,
    *,
    delimiter: str = ",",
    quotechar: str = '"',
    encoding: str = "utf-8",
    errors: str = "replace",
    has_header: bool = True,
    skip_malformed: bool = True,
) -> list[dict[str, Any]] | list[list[str]]:
    """
    Parse a CSV file (variant 4).

    Malformed rows are skipped instead of raising. Returns parsed rows as dicts
    when has_header=True, otherwise as lists of cell strings.
    """
    path = Path(file_path)
    rows: list[dict[str, Any]] | list[list[str]] = []
    fieldnames: list[str] | None = None

    try:
        with path.open(newline="", encoding=encoding, errors=errors) as handle:
            reader = csv.reader(
                handle,
                delimiter=delimiter,
                quotechar=quotechar,
                doublequote=True,
                strict=False,
            )

            for raw_row in reader:
                try:
                    if not raw_row or all(cell.strip() == "" for cell in raw_row):
                        continue

                    if has_header and fieldnames is None:
                        fieldnames = [cell.strip() for cell in raw_row]
                        if not fieldnames or all(name == "" for name in fieldnames):
                            fieldnames = None
                        continue

                    if has_header:
                        if fieldnames is None:
                            continue
                        row_dict = {
                            name: (raw_row[i].strip() if i < len(raw_row) else "")
                            for i, name in enumerate(fieldnames)
                        }
                        rows.append(row_dict)  # type: ignore[arg-type]
                    else:
                        rows.append([cell.strip() for cell in raw_row])  # type: ignore[arg-type]

                except csv.Error:
                    if not skip_malformed:
                        raise
                    continue
                except Exception:
                    if not skip_malformed:
                        raise
                    continue

    except OSError:
        return []
    except csv.Error:
        return rows
    except Exception:
        return rows

    return rows
