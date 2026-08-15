import json


# Specification:
# Inputs:
# - json_text: a string containing JSON text.
#
# Edge cases:
# - Empty string or whitespace-only string.
# - JSON representing any valid JSON value, including object, array, string,
#   number, boolean, or null.
# - Leading or trailing whitespace around otherwise valid JSON.
#
# Failure modes:
# - Raise TypeError if json_text is not a string.
# - Raise ValueError if json_text is empty/whitespace-only or not valid JSON.


def load_json_from_string(json_text: str):
    if not isinstance(json_text, str):
        raise TypeError("json_text must be a string")

    if json_text.strip() == "":
        raise ValueError("json_text must not be empty or whitespace only")

    try:
        return json.loads(json_text)
    except json.JSONDecodeError as exc:
        raise ValueError("json_text is not valid JSON") from exc
