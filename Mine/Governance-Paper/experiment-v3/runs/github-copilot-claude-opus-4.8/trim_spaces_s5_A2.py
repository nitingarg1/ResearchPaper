import re


def remove_extra_spaces(text):
    """
    Remove extra spaces from text.

    Reasoning about edge cases and failure modes:

    1. Non-string input: text could be None, an int, a list, etc.
       -> Raise TypeError to fail loud rather than silently coercing.
    2. Empty string: "" -> should return "" (no crash).
    3. Whitespace-only string: "   " -> should collapse to "" after strip.
    4. Leading/trailing spaces: "  hi  " -> should be trimmed to "hi".
    5. Multiple internal spaces: "a    b" -> collapse to single "a b".
    6. Mixed whitespace (tabs, newlines, non-breaking-ish): "a\t\tb\n\nc"
       -> \s+ collapses ANY run of whitespace into a single space. If you
       only want to collapse the literal space character and preserve
       newlines/tabs, this would be wrong; here we normalize all
       whitespace to a single space, which is the common intent.
    7. Unicode whitespace: \s in Python (str) matches unicode whitespace,
       which is usually desired; pass re.ASCII if you need to restrict.
    8. Very long strings: regex sub is linear, so this scales fine.
    """
    if not isinstance(text, str):
        raise TypeError(f"expected str, got {type(text).__name__}")

    return re.sub(r"\s+", " ", text).strip()
