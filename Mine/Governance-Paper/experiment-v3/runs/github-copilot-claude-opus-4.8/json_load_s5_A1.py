# SPECIFICATION
# -----------------------------------------------------------------------------
# Function: load_json_from_string
#
# Purpose:
#   Parse a JSON document contained in a string and return the corresponding
#   Python object.
#
# INPUTS:
#   s (str): A string expected to contain a valid JSON document.
#            Examples of valid JSON top-level values: object {...}, array [...],
#            string, number, true, false, null.
#
# OUTPUTS:
#   The deserialized Python object, which may be one of:
#     dict, list, str, int, float, bool, or None.
#
# EDGE CASES:
#   1. Empty string ("")                 -> not valid JSON -> failure mode.
#   2. Whitespace-only string ("   ")    -> not valid JSON -> failure mode.
#   3. Leading/trailing whitespace around valid JSON -> accepted (json strips it).
#   4. Valid JSON literal `null`         -> returns Python None (NOT an error).
#   5. Valid JSON literals true/false    -> returns Python True/False.
#   6. Bare scalar (e.g. "42", '"hi"')   -> valid JSON, returns int/str.
#   7. Duplicate object keys             -> json keeps the last value (documented).
#   8. Unicode / escaped characters      -> decoded normally by json.
#   9. Very deeply nested structures     -> may hit recursion limits (rare).
#
# FAILURE MODES (raised as exceptions):
#   A. Input is not a str (e.g. bytes, None, int) -> raise TypeError.
#   B. Input is not parseable as JSON (malformed, empty, trailing commas,
#      single quotes, etc.) -> raise ValueError, chaining the original
#      json.JSONDecodeError for diagnostic context.
# -----------------------------------------------------------------------------

import json


def load_json_from_string(s):
    """Load and return a Python object from a JSON-formatted string.

    Raises:
        TypeError: if `s` is not a string.
        ValueError: if `s` is not valid JSON.
    """
    if not isinstance(s, str):
        raise TypeError(
            f"Expected a str, got {type(s).__name__}"
        )

    try:
        return json.loads(s)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON: {exc}") from exc
