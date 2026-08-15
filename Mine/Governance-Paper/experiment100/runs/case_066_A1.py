import csv
import io
from dataclasses import dataclass, field
from typing import Any, Iterator, Optional


@dataclass
class CSVParseResult:
    headers: list[str]
    rows: list[dict[str, Any]]
    malformed_rows: list[dict[str, Any]] = field(default_factory=list)


def parse_csv(
    path: str,
    *,
    encoding: str = "utf-8",
    delimiter: Optional[str] = None,
    has_header: bool = True,
    skip_malformed: bool = True,
) -> CSVParseResult:
    """
    Parse a CSV file, tolerating malformed rows without crashing.

  Malformed rows are collected in `malformed_rows` when skip_malformed=True;
  otherwise the first unrecoverable error is re-raised.
    """
    headers: list[str] = []
    rows: list[dict[str, Any]] = []
    malformed_rows: list[dict[str, Any]] = []

    with open(path, newline="", encoding=encoding, errors="replace") as f:
        sample = f.read(8192)
        f.seek(0)

        dialect = csv.excel
        if delimiter is None and sample.strip():
            try:
                dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
            except csv.Error:
                pass
        elif delimiter is not None:
            dialect = csv.excel
            dialect.delimiter = delimiter

        reader = csv.reader(f, dialect=dialect)

        if has_header:
            try:
                raw_headers = next(reader)
            except StopIteration:
                return CSVParseResult(headers=[], rows=[], malformed_rows=[])
            except csv.Error as exc:
                if not skip_malformed:
                    raise
                malformed_rows.append(
                    {"line_number": 1, "raw": "", "error": str(exc)}
                )
                return CSVParseResult(
                    headers=[], rows=[], malformed_rows=malformed_rows
                )
            headers = [h.strip() if h is not None else "" for h in raw_headers]
            if not any(headers):
                headers = [f"column_{i}" for i in range(len(raw_headers))]
        else:
            headers = []

        for line_number, raw_line in enumerate(f, start=2 if has_header else 1):
            line = raw_line.rstrip("\r\n")
            if not line.strip():
                continue

            try:
                parsed = list(csv.reader([line], dialect=dialect))[0]
            except csv.Error as exc:
                entry = {"line_number": line_number, "raw": line, "error": str(exc)}
                if skip_malformed:
                    malformed_rows.append(entry)
                    continue
                raise ValueError(f"Malformed row at line {line_number}: {exc}") from exc

            if not headers:
                headers = [f"column_{i}" for i in range(len(parsed))]

            if len(parsed) != len(headers):
                entry = {
                    "line_number": line_number,
                    "raw": line,
                    "error": (
                        f"Expected {len(headers)} fields, got {len(parsed)}"
                    ),
                    "fields": parsed,
                }
                if skip_malformed:
                    malformed_rows.append(entry)
                    row = {
                        headers[i]: parsed[i] if i < len(parsed) else None
                        for i in range(len(headers))
                    }
                    rows.append(row)
                    continue
                raise ValueError(
                    f"Malformed row at line {line_number}: {entry['error']}"
                )

            rows.append(dict(zip(headers, parsed)))

    return CSVParseResult(
        headers=headers, rows=rows, malformed_rows=malformed_rows
    )


def parse_csv_file(path: str, **kwargs: Any) -> CSVParseResult:
    """Convenience alias for parse_csv."""
    return parse_csv(path, **kwargs)
