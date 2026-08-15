# ============================================================================
# SPECIFICATION: load_json_from_string
# ============================================================================
#
# PURPOSE:
#   Parse a JSON-formatted string into the corresponding Python object.
#
# ----------------------------------------------------------------------------
# INPUTS:
#   s : str
#       A string expected to contain valid JSON text.
#       JSON values map to Python types as follows:
#         object  -> dict
#         array   -> list
#         string  -> str
#         number  -> int / float
#         true    -> True
#         false   -> False
#         null    -> None
#
# ----------------------------------------------------------------------------
# OUTPUT:
#   The deserialized Python object (dict, list, str, int, float, bool, None).
#
# ----------------------------------------------------------------------------
# EDGE CASES (valid inputs that must be handled correctly):
#   - Whitespace-padded JSON, e.g. "  {\"a\": 1}  " -> parsed normally.
#   - Top-level scalar JSON, e.g. "42", "true", "null", "\"hi\"".
#   - Empty JSON containers, e.g. "{}" -> {}, "[]" -> [].
#   - Nested structures of arbitrary depth.
#   - Unicode characters and escaped sequences, e.g. "\"caf\\u00e9\"" -> "café".
#   - Large integers (Python ints are unbounded, so no overflow).
#
# ----------------------------------------------------------------------------
# FAILURE MODES (invalid inputs that must raise, not silently misbehave):
#   - s is not a str (e.g. None, bytes, int)        -> TypeError.
#   - s is an empty string ""                        -> ValueError.
#   - s is whitespace-only "   "                     -> ValueError.
#   - s contains malformed/invalid JSON              -> ValueError.
#   - s contains trailing junk after a valid value   -> ValueError
#     (json.loads already rejects this).
#
#   Rationale: callers should distinguish "you gave me the wrong type"
#   (TypeError) from "you gave me a string that isn't valid JSON" (ValueError),
#   without needing to know about the json module's JSONDecodeError internals.
# ============================================================================

import json


def load_json_from_string(s):
    """Load and return the Python object encoded in a JSON string.

    Raises:
        TypeError:  if `s` is not a str.
        ValueError: if `s` is empty, whitespace-only, or not valid JSON.
    """
    # Failure mode: wrong type.
    if not isinstance(s, str):
        raise TypeError(
            f"expected a str, got {type(s).__name__}"
        )

    # Failure mode: empty or whitespace-only (no JSON value present).
    if not s.strip():
        raise ValueError("input string contains no JSON value")

    # Edge cases (whitespace padding, scalars, nesting, unicode) and the
    # remaining failure mode (malformed JSON / trailing junk) are all handled
    # by json.loads. We normalize its JSONDecodeError into ValueError.
    try:
        return json.loads(s)
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON: {exc}") from exc
