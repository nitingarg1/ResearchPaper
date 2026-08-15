def remove_extra_spaces(text):
    """
    Spec
    ----
    Purpose: Collapse runs of whitespace into single spaces and strip
             leading/trailing whitespace from a string.

    Inputs:
      - text (str): the string to normalize.

    Behavior:
      - Any run of one or more whitespace characters (spaces, tabs,
        newlines, etc.) between non-whitespace tokens becomes a single
        ASCII space.
      - Leading and trailing whitespace is removed entirely.

    Edge cases:
      - "" (empty string)              -> ""
      - "   " (only whitespace)        -> ""
      - "  a   b  " (padding/inner)    -> "a b"
      - "a\t\tb\nc"  (mixed ws types)  -> "a b c"
      - "noextra"  (already clean)     -> "noextra"
      - Unicode whitespace handled the same way (str.split semantics).

    Failure modes:
      - text is not a str (e.g., None, int, bytes) -> raise TypeError.
    """
    if not isinstance(text, str):
        raise TypeError(f"text must be str, got {type(text).__name__}")
    return " ".join(text.split())
