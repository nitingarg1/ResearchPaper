# SPECIFICATION
# ----------------------------------------------------------------------
# Function: load_json
#
# Purpose:
#   Parse a JSON document contained in a string and return the
#   corresponding Python object.
#
# Inputs:
#   - s: the JSON text to parse.
#       Expected type: str (or bytes/bytearray, which json.loads accepts
#       and decodes as UTF-8/UTF-16/UTF-32 per RFC 4627).
#
# Output:
#   - The deserialized Python object. Depending on the JSON content this
#     may be a dict, list, str, int, float, bool, or None.
#
# Edge cases:
#   - Empty string ("") or whitespace-only string -> not valid JSON.
#   - Leading/trailing whitespace around valid JSON -> allowed (json
#     tolerates surrounding whitespace).
#   - Top-level scalars (e.g. "42", "true", "null", "\"hi\"") -> valid
#     JSON and returned as the matching Python value.
#   - Duplicate object keys -> last key wins (standard json behavior).
#   - Very deeply nested structures -> may hit recursion limits.
#   - Non-string, non-bytes input (e.g. None, int, list) -> rejected.
#
# Failure modes:
#   - Input is not str/bytes/bytearray -> raise TypeError.
#   - Input is not well-formed JSON (syntax error, truncated, trailing
#     data, etc.) -> raise ValueError carrying the original parser
#     message. (json.JSONDecodeError is a subclass of ValueError.)
# ----------------------------------------------------------------------

import json


def load_json(s):
    if not isinstance(s, (str, bytes, bytearray)):
        raise TypeError(
            f"expected str, bytes, or bytearray, got {type(s).__name__}"
        )

    try:
        return json.loads(s)
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON: {exc}") from exc
