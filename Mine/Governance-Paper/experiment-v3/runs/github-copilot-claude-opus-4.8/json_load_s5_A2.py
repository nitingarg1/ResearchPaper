import json
from typing import Any


def load_json_from_string(s: Any) -> Any:
    """Parse JSON from a string and return the resulting Python object.

    Edge cases / failure modes considered:
    - s is not a str/bytes/bytearray (e.g. None, int) -> TypeError.
    - bytes/bytearray input: json.loads accepts these (detects/handles
      UTF-8/16/32 BOM per the JSON spec), so we allow them.
    - Empty or whitespace-only string -> not valid JSON -> raise ValueError.
    - Leading/trailing whitespace around valid JSON -> json.loads tolerates it.
    - Leading UTF-8 BOM (\\ufeff) in a str -> json.loads rejects it, so strip it.
    - Malformed JSON (bad syntax, trailing commas, single quotes, NaN handling,
      trailing garbage after a valid value) -> json.JSONDecodeError, which we
      re-raise as ValueError with context (JSONDecodeError already subclasses
      ValueError, but we make the message explicit).
    - Very deeply nested JSON could blow the recursion limit; that surfaces as
      RecursionError from the decoder and is left to propagate.
    """
    if isinstance(s, (bytes, bytearray)):
        data: Any = s
    elif isinstance(s, str):
        # Strip a leading BOM that json.loads would otherwise reject.
        data = s.lstrip("\ufeff")
    else:
        raise TypeError(
            f"expected str, bytes, or bytearray, got {type(s).__name__}"
        )

    try:
        return json.loads(data)
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON: {exc}") from exc
