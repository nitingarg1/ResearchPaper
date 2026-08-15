import json
from typing import Any


def load_json_from_string(value: str) -> Any:
    # Edge cases handled:
    # - non-string input -> TypeError
    # - empty/whitespace-only string -> ValueError
    # - invalid JSON syntax -> ValueError with original position info
    if not isinstance(value, str):
        raise TypeError(f"Expected str, got {type(value).__name__}")

    if not value.strip():
        raise ValueError("Input string is empty or whitespace only")

    try:
        return json.loads(value)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}"
        ) from exc
