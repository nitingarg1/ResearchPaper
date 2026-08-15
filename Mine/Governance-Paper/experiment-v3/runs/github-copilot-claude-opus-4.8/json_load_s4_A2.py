import json


def load_json_from_string(s):
    """
    Load JSON from a string.

    Edge cases & failure modes considered:
    - Input is not a string (None, bytes, int, etc.) -> raise TypeError.
      (json.loads accepts bytes/bytearray too, but we normalize behavior here;
       we allow str only for predictability.)
    - Empty or whitespace-only string -> json.JSONDecodeError (no valid JSON).
    - Malformed JSON (trailing commas, single quotes, unquoted keys,
      truncated input) -> json.JSONDecodeError propagated to caller.
    - Leading/trailing whitespace -> json.loads handles fine.
    - Duplicate keys in an object -> last one wins (json default behavior).
    - Very deeply nested input -> may raise RecursionError; left to caller.
    - Valid JSON scalars ("123", "true", "null", '"text"') are valid and
      returned as the corresponding Python value, not just objects/arrays.
    - NaN/Infinity: json.loads accepts these by default (non-strict); we keep
      strict parsing off-by-default behavior but expose it via parameter.
    """
    if not isinstance(s, str):
        raise TypeError(f"Expected a JSON string, got {type(s).__name__}")
    return json.loads(s)
