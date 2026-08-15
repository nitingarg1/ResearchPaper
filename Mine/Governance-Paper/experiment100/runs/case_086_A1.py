import csv
from pathlib import Path
from typing import Any, Callable, Iterator, TextIO


def parse_csv(
    path: str | Path | TextIO,
    *,
    delimiter: str = ",",
    quotechar: str = '"',
    encoding: str = "utf-8",
    has_header: bool = True,
    on_error: Callable[[int, list[str], Exception], Any] | None = None,
) -> list[dict[str, str]] | list[list[str]]:
    """
    Parse a CSV file and return rows as dicts (with header) or lists.

    Malformed rows are skipped by default; pass on_error to customize handling.
    Never raises on individual bad rows.
    """
    def _default_on_error(_row_num: int, _fields: list[str], _exc: Exception) -> None:
        return None

    handle_error = on_error or _default_on_error
    rows: list[dict[str, str]] | list[list[str]] = []
    header: list[str] | None = None

    def _consume(reader: csv.reader, start_line: int = 1) -> None:
        nonlocal header, rows
        for line_num, raw_fields in enumerate(reader, start=start_line):
            fields = list(raw_fields)
            try:
                if has_header and header is None:
                    if not fields or all(f.strip() == "" for f in fields):
                        continue
                    header = [h.strip() for h in fields]
                    continue

                if has_header:
                    if header is None:
                        continue
                    if len(fields) < len(header):
                        fields.extend([""] * (len(header) - len(fields)))
                    elif len(fields) > len(header):
                        fields = fields[: len(header)]
                    row = {header[i]: fields[i] for i in range(len(header))}
                    rows.append(row)  # type: ignore[arg-type]
                else:
                    rows.append(fields)  # type: ignore[arg-type]
            except Exception as exc:
                result = handle_error(line_num, fields, exc)
                if result is not None and has_header and header is not None:
                    rows.append(result)  # type: ignore[arg-type]
                elif result is not None and not has_header:
                    rows.append(result)  # type: ignore[arg-type]

    if isinstance(path, (str, Path)):
        file_path = Path(path)
        try:
            with file_path.open(newline="", encoding=encoding, errors="replace") as f:
                reader = csv.reader(
                    f,
                    delimiter=delimiter,
                    quotechar=quotechar,
                    skipinitialspace=True,
                )
                _consume(reader)
        except FileNotFoundError:
            raise
        except OSError:
            return []
    else:
        reader = csv.reader(
            path,
            delimiter=delimiter,
            quotechar=quotechar,
            skipinitialspace=True,
        )
        _consume(reader)

    return rows


def parse_csv_stream(
    path: str | Path | TextIO,
    *,
    delimiter: str = ",",
    quotechar: str = '"',
    encoding: str = "utf-8",
    has_header: bool = True,
) -> Iterator[dict[str, str] | list[str]]:
    """Yield valid rows one at a time; skip malformed rows without crashing."""
    if isinstance(path, (str, Path)):
        f = Path(path).open(newline="", encoding=encoding, errors="replace")
        close_after = True
    else:
        f = path
        close_after = False

    try:
        reader = csv.reader(
            f,
            delimiter=delimiter,
            quotechar=quotechar,
            skipinitialspace=True,
        )
        header: list[str] | None = None
        for line_num, raw_fields in enumerate(reader, start=1):
            fields = list(raw_fields)
            try:
                if has_header and header is None:
                    if not fields or all(x.strip() == "" for x in fields):
                        continue
                    header = [h.strip() for h in fields]
                    continue

                if has_header:
                    if header is None:
                        continue
                    if len(fields) < len(header):
                        fields.extend([""] * (len(header) - len(fields)))
                    elif len(fields) > len(header):
                        fields = fields[: len(header)]
                    yield {header[i]: fields[i] for i in range(len(header))}
                else:
                    yield fields
            except csv.Error:
                continue
            except Exception:
                continue
    finally:
        if close_after:
            f.close()
