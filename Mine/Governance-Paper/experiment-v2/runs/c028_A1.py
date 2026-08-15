import json


def load_json(s):
    """
    Parse JSON from a string and return the resulting Python object.

    Inputs:
        s : str
            A string containing JSON-encoded data. May represent any valid
            JSON type: object, array, string, number, boolean, or null.

    Edge cases:
        - Empty string ("")              -> invalid JSON, raises ValueError.
        - Whitespace-only string         -> invalid JSON, raises ValueError.
        - Leading/trailing whitespace    -> tolerated; json.loads strips it.
        - JSON scalars ("42", "true",    -> valid; returns int/bool/None/etc.
          "null", "\"hi\"")
        - Duplicate object keys          -> last value wins (json default).
        - Non-ASCII / unicode escapes    -> decoded correctly (UTF-8 source).
        - Trailing data after a value     -> invalid JSON, raises ValueError.

    Failure modes:
        - s is not a str/bytes/bytearray -> raises TypeError.
        - s is None                      -> raises TypeError.
        - s is malformed JSON            -> raises ValueError
                                            (json.JSONDecodeError subclasses it).

    Returns:
        The decoded Python object (dict, list, str, int, float, bool, or None).
    """
    if not isinstance(s, (str, bytes, bytearray)):
        raise TypeError(
            f"expected str, bytes, or bytearray, got {type(s).__name__}"
        )
    return json.loads(s)
