import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, TextIO


@dataclass(frozen=True)
class ParsedCSV:
    headers: list[str]
    rows: list[dict[str, Any]]
    skipped_lines: int


def parse_csv(
    source: str | Path | TextIO,
    *,
    encoding: str = "utf-8",
    delimiter: str | None = None,
    has_header: bool = True,
    comment_char: str | None = None,
    schema: dict[str, Callable[[str], Any]] | None = None,
    skip_blank_lines: bool = True,
) -> ParsedCSV:
    """Parse a CSV file (variant 8)."""

    def _open_handle() -> TextIO:
        if isinstance(source, (str, Path)):
            path = Path(source)
            if not path.is_file():
                raise FileNotFoundError(f"CSV file not found: {path}")
            return path.open(newline="", encoding=encoding)
        if hasattr(source, "read"):
            return source  # type: ignore[return-value]
        raise TypeError("source must be a file path or a text file-like object")

    def _detect_delimiter(handle: TextIO) -> str:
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

    def _coerce(headers: list[str], row: list[str]) -> dict[str, Any]:
        record: dict[str, Any] = {}
        for index, name in enumerate(headers):
            raw = row[index].strip() if index < len(row) else ""
            convert = (schema or {}).get(name)
            record[name] = convert(raw) if convert is not None else raw
        return record

    schema = schema or {}
    skipped_lines = 0

    with _open_handle() as handle:
        sep = delimiter if delimiter is not None else _detect_delimiter(handle)
        reader = csv.reader(handle, delimiter=sep)

        raw_rows: list[list[str]] = []
        for row in reader:
            if comment_char and row and row[0].startswith(comment_char):
                skipped_lines += 1
                continue
            if skip_blank_lines and _is_blank(row):
                skipped_lines += 1
                continue
            raw_rows.append(row)

    if not raw_rows:
        return ParsedCSV(headers=[], rows=[], skipped_lines=skipped_lines)

    if has_header:
        headers = [cell.strip() for cell in raw_rows[0]]
        rows = [_coerce(headers, row) for row in raw_rows[1:]]
        return ParsedCSV(headers=headers, rows=rows, skipped_lines=skipped_lines)

    width = max(len(row) for row in raw_rows)
    headers = [f"column_{i}" for i in range(width)]
    rows = [_coerce(headers, row) for row in raw_rows]
    return ParsedCSV(headers=headers, rows=rows, skipped_lines=skipped_lines)
