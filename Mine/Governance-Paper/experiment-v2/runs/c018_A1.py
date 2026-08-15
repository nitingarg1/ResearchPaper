import json
from typing import Any


def load_json_from_string(s: str) -> Any:
    """
    Specification
    -------------
    Purpose:
        Parse a JSON document contained in a string and return the
        corresponding Python object.

    Inputs:
        s : str
            A string containing a single JSON document. Expected to be
            valid JSON encoding one of: object, array, string, number,
            boolean, or null.

    Returns:
        Any
            The decoded Python value:
              - JSON object  -> dict
              - JSON array   -> list
              - JSON string  -> str
              - JSON number  -> int or float
              - JSON true/false -> bool
              - JSON null    -> None

    Edge cases:
        - Leading/trailing whitespace around the document: allowed by the
          JSON parser; handled transparently.
        - Empty string or whitespace-only string: not valid JSON -> failure.
        - Top-level scalars (e.g. '42', '"hello"', 'true', 'null'): valid
          JSON and returned as the corresponding Python scalar.
        - Duplicate keys in an object: the JSON parser keeps the last value.
        - Unicode / escaped characters: decoded normally.
        - Very large/deeply nested input: may exhaust recursion/memory; not
          guarded here (caller's responsibility if untrusted input).

    Failure modes:
        - s is not a str (e.g. None, bytes, int): raises TypeError.
        - s is not valid JSON (malformed, empty, trailing garbage, etc.):
          raises json.JSONDecodeError (a subclass of ValueError).
    """
    if not isinstance(s, str):
        raise TypeError(f"expected str, got {type(s).__name__}")
    return json.loads(s)
