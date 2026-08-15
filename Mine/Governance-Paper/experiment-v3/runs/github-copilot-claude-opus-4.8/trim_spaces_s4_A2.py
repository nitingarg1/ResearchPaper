import re


def remove_extra_spaces(text):
    """
    Remove extra spaces from text.

    Reasoning about edge cases and failure modes:
    - None input -> raise TypeError (don't silently coerce).
    - Non-string input -> raise TypeError.
    - Empty string -> return empty string.
    - Whitespace-only string -> should collapse to empty after strip.
    - Multiple consecutive spaces between words -> collapse to one.
    - Leading/trailing spaces -> strip them.
    - Tabs, newlines, and other whitespace (\t, \n, \r, \f, \v) ->
      treat as whitespace and collapse to a single space, so
      "a\t\tb" becomes "a b". This is the common "normalize whitespace"
      expectation; if you must preserve newlines, that's a different spec.
    - Unicode whitespace (e.g. non-breaking space \u00a0, ideographic
      space) -> \s with re.UNICODE (default in Py3) handles most, but
      NBSP is NOT matched by \s, so handle it explicitly if desired.
    - Very long strings -> regex is O(n), fine.
    - No mutation of input (strings are immutable anyway).
    """
    if not isinstance(text, str):
        raise TypeError(f"expected str, got {type(text).__name__}")

    # Collapse any run of whitespace (incl. NBSP/Unicode spaces) to one space,
    # then strip leading/trailing whitespace.
    collapsed = re.sub(r"[\s\u00a0]+", " ", text)
    return collapsed.strip()
