import csv
from pathlib import Path
from typing import Any, BinaryIO, TextIO


def parse_csv(
    source: str | Path | TextIO | BinaryIO,
    *,
    delimiter: str = ",",
    quotechar: str = '"',
    encoding: str = "utf-8",
    errors: str = "replace",
    has_header: bool = True,
    skip_malformed: bool = True,
) -> tuple[list[dict[str, Any]] | list[list[str]], list[tuple[int, str]]]:
    """
    Parse a CSV file (variant 6).

    Malformed rows are skipped instead of raising. Returns (rows, failures)
    where failures is a list of (line_number, error_message).
    """
    rows: list[dict[str, Any]] | list[list[str]] = []
    failures: list[tuple[int, str]] = []
    fieldnames: list[str] | None = None

    def _record_failure(line_number: int, message: str) -> None:
        if skip_malformed:
            failures.append((line_number, message))
            return
        raise ValueError(f"line {line_number}: {message}")

    def _consume(reader: csv.reader) -> None:
        nonlocal fieldnames
        for line_number, raw_row in enumerate(reader, start=1):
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

            except csv.Error as exc:
                _record_failure(line_number, str(exc))
            except Exception as exc:
                _record_failure(line_number, str(exc))

    try:
        if isinstance(source, (str, Path)):
            path = Path(source)
            with path.open(newline="", encoding=encoding, errors=errors) as handle:
                reader = csv.reader(
                    handle,
                    delimiter=delimiter,
                    quotechar=quotechar,
                    doublequote=True,
                    strict=False,
                )
                _consume(reader)
        elif hasattr(source, "read"):
            if isinstance(source, (TextIO, BinaryIO)) or hasattr(source, "encoding"):
                reader = csv.reader(
                    source,
                    delimiter=delimiter,
                    quotechar=quotechar,
                    doublequote=True,
                    strict=False,
                )
                _consume(reader)
            else:
                text = source.read()
                if isinstance(text, bytes):
                    text = text.decode(encoding, errors=errors)
                reader = csv.reader(
                    text.splitlines(),
                    delimiter=delimiter,
                    quotechar=quotechar,
                    doublequote=True,
                    strict=False,
                )
                _consume(reader)
        else:
            raise TypeError("source must be a file path or text/binary file-like object")

    except FileNotFoundError:
        failures.append((0, "file not found"))
    except OSError as exc:
        failures.append((0, str(exc)))
    except csv.Error as exc:
        failures.append((0, str(exc)))
    except Exception as exc:
        failures.append((0, str(exc)))

    return rows, failures
