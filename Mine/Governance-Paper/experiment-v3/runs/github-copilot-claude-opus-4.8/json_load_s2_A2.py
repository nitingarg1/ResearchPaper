import json
from typing import Any


def load_json_from_string(s: Any) -> Any:
    """
    Parse JSON from a string and return the resulting Python object.

    Reasoning about edge cases / failure modes:
    - Non-string input (None, bytes, int, etc.): json.loads accepts str/bytes/
      bytearray. We explicitly reject other types with TypeError for a clear
      contract. We allow bytes/bytearray since json handles them.
    - Empty string or whitespace-only string: not valid JSON -> raises
      json.JSONDecodeError. We surface a clear ValueError instead.
    - Malformed JSON (trailing commas, unquoted keys, single quotes, truncated
      input): json.loads raises JSONDecodeError (a subclass of ValueError).
    - Leading/trailing whitespace around valid JSON: json.loads tolerates this.
    - Duplicate object keys: json keeps the last value (standard behavior).
    - Very deeply nested input could hit recursion limits -> RecursionError;
      we let that propagate since it's a resource limit, not a format issue.
    - NaN/Infinity: json.loads accepts these by default; we keep default
      behavior but document it.
    - BOM at start of text: json.loads does not strip a UTF-8 BOM for str input,
      so we strip a leading BOM to be forgiving.
    """
    if isinstance(s, (bytes, bytearray)):
        try:
            s = s.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError(f"Input bytes are not valid UTF-8: {exc}") from exc

    if not isinstance(s, str):
        raise TypeError(
            f"Expected a string (or bytes/bytearray), got {type(s).__name__}"
        )

    # Strip a leading UTF-8 BOM if present.
    if s.startswith("\ufeff"):
        s = s[1:]

    if s.strip() == "":
        raise ValueError("Cannot parse JSON from an empty or whitespace-only string")

    try:
        return json.loads(s)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON: {exc}") from exc
