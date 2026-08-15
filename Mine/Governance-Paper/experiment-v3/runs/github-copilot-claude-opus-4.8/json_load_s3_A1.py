# Specification
# -----------------------------------------------------------------------------
# Function: load_json_from_string
#
# Purpose:
#   Parse a JSON document contained in a string and return the corresponding
#   Python object.
#
# Inputs:
#   - s: the JSON text to parse.
#       Expected type: str (or bytes/bytearray encoded as UTF-8/UTF-16/UTF-32).
#   - default: a sentinel value returned instead of raising when parsing fails.
#       If left as the special _UNSET marker, failures raise instead.
#
# Output:
#   - On success: the decoded Python object (dict, list, str, int, float,
#     bool, or None) depending on the JSON content.
#   - On failure (only when `default` is provided): the `default` value.
#
# Edge cases:
#   - Empty string or whitespace-only string -> invalid JSON (not valid per spec).
#   - Leading/trailing whitespace around valid JSON -> accepted (json.loads strips).
#   - Bytes/bytearray input -> accepted; json.loads decodes UTF-8/16/32.
#   - JSON literals at top level ("null", "true", "false", numbers, strings)
#     -> valid; returns None, True, False, the number, or the string.
#   - Duplicate object keys -> last value wins (standard json behavior).
#   - Very deeply nested structures -> may hit recursion limits (RecursionError).
#   - Non-finite values written as NaN/Infinity -> accepted by default json
#     (lenient parser); note this is technically non-standard JSON.
#
# Failure modes:
#   - s is None or not a str/bytes/bytearray -> TypeError.
#   - s is not syntactically valid JSON -> json.JSONDecodeError (subclass of
#     ValueError) with line/column info.
#   - Unsupported/undecodable byte encoding -> json.JSONDecodeError.
#   - When `default` is supplied, the above TypeError/ValueError are caught and
#     `default` is returned instead of propagating.
# -----------------------------------------------------------------------------

import json

_UNSET = object()


def load_json_from_string(s, default=_UNSET):
    try:
        if not isinstance(s, (str, bytes, bytearray)):
            raise TypeError(
                f"expected str, bytes, or bytearray, got {type(s).__name__}"
            )
        return json.loads(s)
    except (ValueError, TypeError):
        if default is _UNSET:
            raise
        return default
