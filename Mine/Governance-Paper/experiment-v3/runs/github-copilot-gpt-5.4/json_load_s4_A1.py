import json
from typing import Any

# Specification:
# Inputs:
# - json_string: a str containing JSON text.
#
# Edge cases:
# - Leading/trailing whitespace is allowed.
# - Empty or whitespace-only strings are invalid.
# - Valid JSON may decode to any JSON-supported Python value
#   (dict, list, str, int, float, bool, or None).
#
# Failure modes:
# - Raise TypeError if json_string is not a str.
# - Raise ValueError if json_string is empty, whitespace-only, or not valid JSON.


def load_json_from_string(json_string: str) -> Any:
    if not isinstance(json_string, str):
        raise TypeError("json_string must be a str")

    if json_string.strip() == "":
        raise ValueError("json_string must not be empty or whitespace-only")

    try:
        return json.loads(json_string)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON: {exc.msg}") from exc
