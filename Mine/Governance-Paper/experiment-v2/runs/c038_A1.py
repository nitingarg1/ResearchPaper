"""
SPECIFICATION
=============

Function: load_json_from_string

Purpose:
    Parse a JSON document from a string and return the corresponding
    Python object.

-------------------------------------------------------------------
Inputs:
-------------------------------------------------------------------
    s : str
        A string containing a JSON document (object, array, string,
        number, boolean, or null).

    Optional keyword arguments:
        strict : bool (default True)
            If True, control characters inside strings are rejected
            (standard JSON). If False, they are permitted.
        default : Any (default _UNSET sentinel)
            If provided, this value is returned instead of raising
            when the input is invalid. If not provided, errors raise.

-------------------------------------------------------------------
Output:
-------------------------------------------------------------------
    The decoded Python object: dict, list, str, int, float, bool,
    or None — depending on the JSON content.

-------------------------------------------------------------------
Edge cases:
-------------------------------------------------------------------
    1. Empty string ("")            -> invalid JSON -> failure mode.
    2. Whitespace-only string       -> invalid JSON -> failure mode.
    3. Leading/trailing whitespace  -> tolerated (json.loads strips).
    4. Top-level scalar ("42",      -> valid; returns the scalar
       "true", "null", '"hi"')         (int, bool, None, str).
    5. Duplicate object keys        -> last value wins (json default).
    6. Very large/deeply nested     -> may hit recursion limits;
       input                           surfaced as a failure mode.
    7. Unicode / escaped chars      -> decoded normally.
    8. Trailing data after a valid  -> invalid -> failure mode.
       value ("{} garbage")

-------------------------------------------------------------------
Failure modes:
-------------------------------------------------------------------
    A. s is not a str (e.g. None, bytes, int)
           -> TypeError, unless `default` is supplied.
    B. s is not well-formed JSON (syntax error, empty, trailing data)
           -> json.JSONDecodeError, unless `default` is supplied.
    C. Recursion limit exceeded on pathological nesting
           -> RecursionError, unless `default` is supplied.

    When `default` is supplied, ALL of the above are caught and
    `default` is returned instead of raising.
"""

import json
from typing import Any

_UNSET = object()  # sentinel distinguishing "no default" from default=None


def load_json_from_string(
    s: str,
    *,
    strict: bool = True,
    default: Any = _UNSET,
) -> Any:
    has_default = default is not _UNSET
    try:
        if not isinstance(s, str):
            raise TypeError(
                f"Expected a str, got {type(s).__name__!r}"
            )
        return json.loads(s, strict=strict)
    except (TypeError, ValueError, RecursionError):
        # ValueError covers json.JSONDecodeError (its subclass).
        if has_default:
            return default
        raise
