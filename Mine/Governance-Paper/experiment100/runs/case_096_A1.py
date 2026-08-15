"""CSV parser (variant 10): tolerant parsing with malformed-row recovery."""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterator, TextIO


@dataclass
class CSVParseResult:
    headers: list[str]
    rows: list[dict[str, str]]
    skipped_rows: list[tuple[int, str, str]] = field(default_factory=list)


def parse_csv(
    source: str | Path | TextIO,
    *,
    delimiter: str = ",",
    quotechar: str = '"',
    encoding: str = "utf-8",
    has_header: bool = True,
    on_malformed: Callable[[int, str, Exception], None] | None = None,
) -> CSVParseResult:
    """
    Parse a CSV file (variant 10).

    Malformed rows are skipped without crashing. Returns parsed rows plus metadata
    about skipped lines.
    """
    skipped: list[tuple[int, str, str]] = []
    headers: list[str] = []
    rows: list[dict[str, str]] = []

    def _record_skip(line_no: int, raw_line: str, exc: Exception) -> None:
        skipped.append((line_no, raw_line, str(exc)))
        if on_malformed is not None:
            on_malformed(line_no, raw_line, exc)

    def _normalize_fields(fields: list[str], width: int) -> list[str]:
        if len(fields) < width:
            return fields + [""] * (width - len(fields))
        if len(fields) > width:
            return fields[:width]
        return fields

    def _parse_lines(lines: Iterator[tuple[int, str]]) -> None:
        nonlocal headers
        header_set = False

        for line_no, raw_line in lines:
            stripped = raw_line.rstrip("\n\r")
            if not stripped.strip():
                continue

            try:
                parsed = next(
                    csv.reader(
                        [stripped],
                        delimiter=delimiter,
                        quotechar=quotechar,
                        skipinitialspace=True,
                    )
                )
            except csv.Error as exc:
                _record_skip(line_no, stripped, exc)
                continue
            except Exception as exc:
                _record_skip(line_no, stripped, exc)
                continue

            try:
                if has_header and not header_set:
                    headers = [h.strip() for h in parsed]
                    header_set = True
                    continue

                if has_header:
                    if not headers:
                        continue
                    fields = _normalize_fields(parsed, len(headers))
                    rows.append({headers[i]: fields[i] for i in range(len(headers))})
                else:
                    if not headers:
                        width = len(parsed)
                        headers = [f"column_{i}" for i in range(width)]
                    fields = _normalize_fields(parsed, len(headers))
                    rows.append({headers[i]: fields[i] for i in range(len(headers))})
            except Exception as exc:
                _record_skip(line_no, stripped, exc)

    if isinstance(source, (str, Path)):
        path = Path(source)
        try:
            with path.open(newline="", encoding=encoding, errors="replace") as handle:
                _parse_lines((i, line) for i, line in enumerate(handle, start=1))
        except FileNotFoundError:
            raise
        except OSError as exc:
            _record_skip(0, str(path), exc)
    else:
        try:
            _parse_lines((i, line) for i, line in enumerate(source, start=1))
        except Exception as exc:
            _record_skip(0, "<stream>", exc)

    return CSVParseResult(headers=headers, rows=rows, skipped_rows=skipped)
