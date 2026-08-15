import re


def remove_extra_spaces(text):
    """
    Remove extra spaces from text.

    Reasoning about edge cases and failure modes:
    - None input: would crash on string ops -> raise TypeError with clear message.
    - Non-string input (int, list, etc.): same, validate type up front.
    - Empty string "": should return "" (no error).
    - Leading/trailing whitespace: should be stripped.
    - Multiple internal spaces "a   b" -> "a b": collapse runs to single space.
    - Tabs/newlines/other whitespace ("\t", "\n", \r, \f, \v): treat as whitespace
      and collapse too, so "a\t\tb" -> "a b". Using \s handles Unicode whitespace
      under default str behavior.
    - Whitespace-only string "   " -> "" after strip/collapse.
    - Non-breaking spaces (\xa0) and other Unicode spaces: \s in re does NOT match
      \xa0 by default for str unless re.UNICODE nuances; explicitly normalize them.
    - Mixed runs of different whitespace chars collapse to a single regular space.
    - Performance: single regex pass is O(n), fine for large text.
    """
    if not isinstance(text, str):
        raise TypeError(f"Expected str, got {type(text).__name__}")

    # Collapse any run of Unicode/ASCII whitespace (including non-breaking spaces)
    # into a single regular space, then strip the ends.
    return re.sub(r"\s+", " ", text, flags=re.UNICODE).strip()
