import json
from typing import Any


def load_json(s: Any) -> Any:
    """
    Load JSON from a string.

    Reasoning about edge cases and failure modes:
    - Input is not a str/bytes/bytearray -> json.loads raises TypeError;
      we guard explicitly for a clearer message.
    - Empty string or whitespace-only -> invalid JSON; json.loads raises
      JSONDecodeError. We surface a clear ValueError.
    - Malformed JSON (bad syntax, trailing commas, single quotes, NaN as
      bare token depending on settings) -> JSONDecodeError -> ValueError.
    - bytes/bytearray with a BOM or non-UTF-8 encoding -> json.loads (3.6+)
      handles UTF-8/16/32 auto-detection; invalid encoding raises and is
      wrapped as ValueError.
    - Valid JSON scalars (numbers, true/false/null, strings) are returned
      as the corresponding Python objects, not just dict/list.
    - Duplicate object keys: json keeps the last value (standard behavior).
    - Very deeply nested input can hit recursion limits -> RecursionError,
      wrapped as ValueError to avoid leaking interpreter internals.
    """
    if not isinstance(s, (str, bytes, bytearray)):
        raise TypeError(
            f"Expected str, bytes, or bytearray, got {type(s).__name__}"
        )

    try:
        return json.loads(s)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON: {exc}") from exc
    except UnicodeDecodeError as exc:
        raise ValueError(f"Invalid encoding for JSON input: {exc}") from exc
    except RecursionError as exc:
        raise ValueError("JSON input too deeply nested to parse") from exc
