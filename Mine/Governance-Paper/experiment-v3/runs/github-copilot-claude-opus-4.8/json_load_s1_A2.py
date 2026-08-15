import json
from typing import Any


def load_json_from_string(s: Any) -> Any:
    # Edge cases / failure modes reasoned through:
    # 1. Input is not a str/bytes/bytearray -> json.loads raises TypeError; guard explicitly.
    # 2. Input is None -> not valid; treat as TypeError.
    # 3. Empty string or whitespace-only -> json.loads raises JSONDecodeError; surface clearly.
    # 4. Malformed JSON (trailing commas, single quotes, unclosed brackets) -> JSONDecodeError.
    # 5. Leading/trailing whitespace around valid JSON -> json.loads handles fine, no strip needed.
    # 6. BOM (\ufeff) at start -> json.loads fails; strip it.
    # 7. bytes/bytearray with valid encoding (utf-8/16/32) -> json.loads accepts since 3.6.
    # 8. Very deeply nested input -> may hit recursion limit; let it raise (RecursionError).
    # 9. Duplicate keys -> json keeps the last; acceptable default behavior.
    # 10. NaN/Infinity tokens -> json.loads accepts by default; left as-is.
    if not isinstance(s, (str, bytes, bytearray)):
        raise TypeError(
            f"Expected str, bytes, or bytearray, got {type(s).__name__}"
        )

    if isinstance(s, (bytes, bytearray)):
        text = s.decode("utf-8-sig")
    else:
        text = s.lstrip("\ufeff")

    if text.strip() == "":
        raise ValueError("Cannot parse JSON from an empty or whitespace-only string")

    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON: {exc}") from exc
