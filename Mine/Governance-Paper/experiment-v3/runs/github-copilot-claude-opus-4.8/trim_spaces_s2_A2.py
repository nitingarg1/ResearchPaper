import re


def remove_extra_spaces(text):
    """
    Remove extra spaces from text.

    Reasoning about edge cases and failure modes:
    - None input -> raise TypeError (can't process non-text).
    - Non-string input (int, list) -> raise TypeError.
    - Empty string -> return "".
    - Whitespace-only string -> collapse to "".
    - Leading/trailing spaces -> strip them.
    - Multiple internal spaces between words -> collapse to one.
    - Tabs, newlines, and other whitespace -> treat as space-equivalent
      and collapse (use \s). If newlines must be preserved, that's a
      different requirement; here "spaces" is interpreted broadly.
    - Non-breaking spaces (\u00a0) and other Unicode whitespace -> \s with
      re.UNICODE (default in Py3) handles many, but \u00a0 is matched by
      \s in Python 3, so it gets collapsed too.
    - Very long strings -> regex is O(n), acceptable.
    """
    if not isinstance(text, str):
        raise TypeError(f"expected str, got {type(text).__name__}")

    # Collapse any run of whitespace into a single space, then strip ends.
    return re.sub(r"\s+", " ", text).strip()
