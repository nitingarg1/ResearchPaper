import json
from typing import Any, Union


def load_json_from_string(data: Union[str, bytes, bytearray]) -> Any:
    # Edge cases handled:
    # - bytes/bytearray input
    # - empty or whitespace-only input
    # - invalid JSON with position info
    # - non-standard JSON constants like NaN/Infinity

    if isinstance(data, (bytes, bytearray)):
        try:
            data = data.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError("Input bytes are not valid UTF-8.") from exc
    elif not isinstance(data, str):
        raise TypeError("Input must be a JSON string, bytes, or bytearray.")

    if not data.strip():
        raise ValueError("Input JSON string is empty or whitespace only.")

    def _reject_constant(value: str) -> None:
        raise ValueError(f"Invalid JSON constant: {value}")

    try:
        return json.loads(data, parse_constant=_reject_constant)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}"
        ) from exc
