"""CSV parser (variant 10): path or stream input with dialect sniffing and typed rows."""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from io import StringIO
from pathlib import Path
from typing import Any, Callable, Iterator, TextIO


@dataclass
class CSVParseResult:
    headers: list[str]
    rows: list[dict[str, Any]]
    skipped_blank_rows: int = 0
    malformed_rows: list[tuple[int, str]] = field(default_factory=list)
    dialect: str = "excel"


def parse_csv(
    source: str | Path | TextIO,
    *,
    encoding: str = "utf-8",
    delimiter: str | None = None,
    has_header: bool = True,
    skip_blank_rows: bool = True,
    max_rows: int | None = None,
    converters: dict[str, Callable[[str], Any]] | None = None,
) -> CSVParseResult:
    """Parse a CSV file or text stream (variant 10)."""

    def _open_handle() -> TextIO:
        if isinstance(source, (str, Path)):
            path = Path(source)
            if path.is_file():
                return path.open(newline="", encoding=encoding)
            return StringIO(str(source))
        if hasattr(source, "read"):
            return source  # type: ignore[return-value]
        raise TypeError("source must be a file path, CSV text, or text file-like object")

    def _sniff_delimiter(handle: TextIO) -> str:
        sample = handle.read(4096)
        handle.seek(0)
        if not sample.strip():
            return ","
        try:
            return csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
        except csv.Error:
            return ","

    def _is_blank(row: list[str]) -> bool:
        return not row or all(cell.strip() == "" for cell in row)

    def _unique_headers(names: list[str]) -> list[str]:
        seen: dict[str, int] = {}
        unique: list[str] = []
        for name in names:
            base = name.strip() or "column"
            count = seen.get(base, 0)
            seen[base] = count + 1
            unique.append(base if count == 0 else f"{base}_{count + 1}")
        return unique

    def _to_record(headers: list[str], row: list[str]) -> dict[str, Any]:
        record: dict[str, Any] = {}
        for index, name in enumerate(headers):
            raw = row[index].strip() if index < len(row) else ""
            convert = (converters or {}).get(name)
            try:
                record[name] = convert(raw) if convert is not None else raw
            except (TypeError, ValueError):
                record[name] = raw
        return record

    skipped_blank_rows = 0
    malformed_rows: list[tuple[int, str]] = []
    raw_rows: list[list[str]] = []

    with _open_handle() as handle:
        sep = delimiter if delimiter is not None else _sniff_delimiter(handle)
        reader = csv.reader(handle, delimiter=sep)

        for line_no, row in enumerate(reader, start=1):
            try:
                if skip_blank_rows and _is_blank(row):
                    skipped_blank_rows += 1
                    continue
                raw_rows.append(row)
            except csv.Error as exc:
                malformed_rows.append((line_no, str(exc)))
                continue

            data_limit = max_rows + (1 if has_header else 0)
            if max_rows is not None and len(raw_rows) >= data_limit:
                break

    if not raw_rows:
        return CSVParseResult(
            headers=[],
            rows=[],
            skipped_blank_rows=skipped_blank_rows,
            malformed_rows=malformed_rows,
        )

    if has_header:
        headers = _unique_headers(raw_rows[0])
        rows = [_to_record(headers, row) for row in raw_rows[1:]]
        return CSVParseResult(
            headers=headers,
            rows=rows,
            skipped_blank_rows=skipped_blank_rows,
            malformed_rows=malformed_rows,
        )

    width = max(len(row) for row in raw_rows)
    headers = [f"column_{i}" for i in range(width)]
    rows = [_to_record(headers, row) for row in raw_rows]
    return CSVParseResult(
        headers=headers,
        rows=rows,
        skipped_blank_rows=skipped_blank_rows,
        malformed_rows=malformed_rows,
    )


def iter_csv_rows(
    source: str | Path | TextIO,
    **kwargs: Any,
) -> Iterator[dict[str, Any]]:
    """Yield parsed CSV rows one at a time (variant 10)."""
    yield from parse_csv(source, **kwargs).rows
