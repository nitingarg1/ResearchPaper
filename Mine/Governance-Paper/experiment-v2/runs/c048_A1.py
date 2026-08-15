import json


def load_json_from_string(s):
    """
    Load JSON from a string and return the parsed Python object.

    Specification
    -------------
    Inputs:
      - s: the JSON document as a `str`. (Bytes/bytearray are also accepted by
        json.loads, but this contract targets `str`.)

    Returns:
      - The corresponding Python object: dict, list, str, int, float,
        bool, or None.

    Edge cases:
      - Empty string ("") or whitespace-only string -> invalid JSON -> raises.
      - Leading/trailing whitespace around valid JSON -> accepted (json strips it).
      - Top-level scalars ("42", "true", "null", "\"x\"") -> valid JSON, returned as-is.
      - Duplicate object keys -> last value wins (standard json behavior).
      - Very deeply nested input -> may hit recursion limits (RecursionError).

    Failure modes:
      - s is not a str (e.g., None, int, list) -> raise TypeError.
      - s is not well-formed JSON -> raise ValueError (with the offending
        position/reason chained from json.JSONDecodeError).
    """
    if not isinstance(s, str):
        raise TypeError(f"expected str, got {type(s).__name__}")

    try:
        return json.loads(s)
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON: {exc}") from exc
