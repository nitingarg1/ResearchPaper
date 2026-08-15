import json
from typing import Any


def load_json_from_string(json_string: str) -> Any:
    # Edge cases handled:
    # - non-string input
    # - empty or whitespace-only input
    # - invalid JSON syntax
    if not isinstance(json_string, str):
        raise TypeError("json_string must be a string")

    if not json_string.strip():
        raise ValueError("json_string cannot be empty or whitespace only")

    try:
        return json.loads(json_string)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON: {exc.msg}") from exc
