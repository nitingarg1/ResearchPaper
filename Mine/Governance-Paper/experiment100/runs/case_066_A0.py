import csv
from io import StringIO
from pathlib import Path
from typing import Any, Callable, TextIO


def parse_csv(
    source: str | Path | TextIO,
    *,
    has_header: bool = True,
    encoding: str = "utf-8",
    sniff_dialect: bool = True,
    converters: dict[str, Callable[[str], Any]] | None = None,
) -> list[dict[str, Any]] | list[list[str]]:
    """
    Parse a CSV file (variant 7).

    Optionally sniffs delimiter/quoting from a sample and applies per-column converters.
    """
    converters = converters or {}

    def _open_handle() -> TextIO:
        if isinstance(source, (str, Path)):
            path = Path(source)
            if path.is_file():
                return path.open(newline="", encoding=encoding)
            return StringIO(str(source))
        if hasattr(source, "read"):
            return source  # type: ignore[return-value]
        raise TypeError("source must be a file path, CSV text, or text file-like object")

    def _build_reader(handle: TextIO) -> csv.reader:
        if sniff_dialect:
            sample = handle.read(8192)
            handle.seek(0)
            try:
                dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
            except csv.Error:
                dialect = csv.excel
            return csv.reader(handle, dialect=dialect)
        return csv.reader(handle)

    def _is_blank(row: list[str]) -> bool:
        return not row or all(cell.strip() == "" for cell in row)

  def _apply_converters(headers: list[str], row: list[str]) -> dict[str, Any]:
        record: dict[str, Any] = {}
        for index, name in enumerate(headers):
            raw = row[index].strip() if index < len(row) else ""
            convert = converters.get(name)
            record[name] = convert(raw) if convert is not None else raw
        return record

    with _open_handle() as handle:
        reader = _build_reader(handle)
        raw_rows = [row for row in reader if not _is_blank(row)]

    if not raw_rows:
        return []

    if has_header:
        headers = [cell.strip() for cell in raw_rows[0]]
        return [_apply_converters(headers, row) for row in raw_rows[1:]]

    return raw_rows
