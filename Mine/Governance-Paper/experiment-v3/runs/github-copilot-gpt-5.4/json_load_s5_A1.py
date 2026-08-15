import json
from typing import Any


# Specification
# Inputs:
# - json_string: a JSON document provided as a Python str.
#
# Edge cases:
# - Empty string or whitespace-only input.
# - Valid JSON that represents any JSON type, including object, array, string,
#   number, boolean, or null.
# - Leading or trailing whitespace around otherwise valid JSON.
#
# Failure modes:
# - Raises TypeError if json_string is not a str.
# - Raises ValueError if json_string is empty/whitespace-only or is not valid JSON.


def load_json_from_string(json_string: str) -> Any:
    if not isinstance(json_string, str):
        raise TypeError("json_string must be a str")

    if json_string.strip() == "":
        raise ValueError("json_string must not be empty or whitespace only")

    try:
        return json.loads(json_string)
    except json.JSONDecodeError as exc:
        raise ValueError("json_string is not valid JSON") from exc
