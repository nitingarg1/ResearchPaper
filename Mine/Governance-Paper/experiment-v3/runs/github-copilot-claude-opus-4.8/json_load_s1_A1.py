# SPECIFICATION
# ============================================================
# Function: load_json
#
# Purpose:
#   Parse a JSON document contained in a string and return the
#   corresponding Python object.
#
# Inputs:
#   - s (str): The string containing JSON-encoded text.
#   - default (optional): A value to return instead of raising
#       when parsing fails. A sentinel (_UNSET) distinguishes
#       "no default provided" from "default is None".
#
# Output:
#   - On success: the decoded Python object (dict, list, str,
#       int, float, bool, or None) depending on the JSON content.
#   - On failure (only if `default` was provided): the `default`.
#
# Edge cases:
#   - Empty string ("") -> invalid JSON -> failure mode.
#   - String with only whitespace -> invalid JSON -> failure mode.
#   - Leading/trailing whitespace around valid JSON -> accepted
#       (json.loads tolerates surrounding whitespace).
#   - Valid JSON scalars ("null", "true", "false", "42", "3.14",
#       "\"text\"") -> returned as the matching Python value.
#   - Bytes/bytearray input with a BOM or explicit encoding ->
#       not supported here; only `str` is accepted (see below).
#   - Duplicate object keys -> last value wins (json default).
#   - Very deeply nested structures -> may hit recursion limits
#       (RecursionError), surfaced as a failure mode.
#
# Failure modes:
#   - Input is not a `str`: raise TypeError.
#   - Input is not valid JSON: raise ValueError
#       (from json.JSONDecodeError, a subclass of ValueError),
#       UNLESS a `default` was supplied, in which case return it.
#   - RecursionError on pathological nesting is allowed to
#       propagate (not masked by `default`).
# ============================================================

import json

_UNSET = object()


def load_json(s, default=_UNSET):
    if not isinstance(s, str):
        raise TypeError(f"expected str, got {type(s).__name__}")
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        if default is _UNSET:
            raise
        return default
