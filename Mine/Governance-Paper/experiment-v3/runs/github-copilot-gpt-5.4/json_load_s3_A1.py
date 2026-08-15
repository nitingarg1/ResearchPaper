import json
from typing import Any


# Specification:
# Inputs:
# - json_string: a string containing JSON text.
#
# Edge cases:
# - Leading/trailing whitespace should be allowed.
# - Valid JSON may decode to any JSON-supported value, including dict, list,
#   str, int, float, bool, or None.
# - An empty or whitespace-only string should be rejected.
#
# Failure modes:
# - Raise TypeError if json_string is not a string.
# - Raise ValueError if json_string is empty or only whitespace.
# - Raise json.JSONDecodeError if the string is not valid JSON.


def load_json_from_string(json_string: str) -> Any:
    if not isinstance(json_string, str):
        raise TypeError("json_string must be a string")

    if json_string.strip() == "":
        raise ValueError("json_string must not be empty or whitespace only")

    return json.loads(json_string)
