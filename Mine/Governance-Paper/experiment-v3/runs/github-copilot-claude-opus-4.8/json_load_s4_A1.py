# SPECIFICATION
# =============
#
# Function: load_json_from_string
#
# Purpose:
#   Parse a JSON document contained in a string and return the
#   corresponding Python object.
#
# Inputs:
#   - s: the JSON text to parse.
#       * Expected type: str.
#       * May also be bytes or bytearray (json.loads accepts these if they
#         contain a valid UTF-8/16/32 BOM-prefixed or plain encoding).
#   - strict (keyword, default True): forwarded to json.loads. When True,
#     control characters inside strings are disallowed.
#
# Output:
#   - The decoded Python value: dict, list, str, int, float, bool, or None,
#     depending on the JSON content.
#
# Edge cases:
#   - Empty string ""            -> not valid JSON -> failure mode (ValueError).
#   - Whitespace-only string     -> not valid JSON -> failure mode (ValueError).
#   - Leading/trailing whitespace around a valid value -> accepted (json
#     ignores surrounding whitespace).
#   - JSON literals "null"/"true"/"false" -> None / True / False.
#   - Bare scalar like "42" or "\"hi\"" -> valid (returns 42 / "hi").
#   - Duplicate object keys      -> last value wins (standard json behavior).
#   - Very large / deeply nested input -> may raise RecursionError; surfaced
#     to the caller (not silently swallowed).
#   - bytes input with a valid encoding -> accepted.
#
# Failure modes (exceptions raised):
#   - TypeError: if s is None or not a str/bytes/bytearray.
#   - ValueError: if s is not syntactically valid JSON. This wraps the
#     underlying json.JSONDecodeError (a subclass of ValueError) and includes
#     the line/column context in the message.
#
# Guarantees:
#   - Pure function: no I/O, no global state mutation.
#   - Either returns a valid decoded object or raises; never returns None to
#     signal an error (None is reserved for the JSON literal null).

import json


def load_json_from_string(s, *, strict=True):
    if not isinstance(s, (str, bytes, bytearray)):
        raise TypeError(
            f"expected str, bytes, or bytearray, got {type(s).__name__}"
        )

    try:
        return json.loads(s, strict=strict)
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON: {exc}") from exc
