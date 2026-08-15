import json
from typing import Any


# Specification:
# Inputs:
# - text: a string containing JSON data.
#
# Edge cases:
# - text is an empty string or only whitespace.
# - text contains leading/trailing whitespace around valid JSON.
# - text contains valid JSON for any JSON type (object, array, string, number, boolean, or null).
#
# Failure modes:
# - Raise TypeError if text is not a string.
# - Raise ValueError if text does not contain valid JSON.
def load_json_from_string(text: str) -> Any:
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError("text does not contain valid JSON") from exc
