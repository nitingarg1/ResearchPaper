def remove_extra_spaces(text):
    """
    Remove extra spaces from text.

    Specification
    -------------
    Inputs:
        text : str
            Arbitrary text that may contain redundant whitespace, including
            multiple consecutive spaces, leading/trailing spaces, and runs of
            mixed whitespace (tabs, newlines) treated as separators.

    Behavior:
        - Collapse any run of whitespace characters into a single space.
        - Strip leading and trailing whitespace from the result.

    Edge cases:
        - Empty string ""              -> returns ""
        - String of only whitespace    -> returns ""
        - Single word, no spaces       -> returned unchanged
        - Leading/trailing spaces       -> stripped
        - Tabs/newlines between words   -> normalized to a single space
        - Unicode whitespace            -> normalized (str.split() handles it)

    Failure modes:
        - Non-str input (e.g., None, int, list) -> raises TypeError.
        - Bytes input                            -> raises TypeError (must decode first).
    """
    if not isinstance(text, str):
        raise TypeError(f"text must be a str, got {type(text).__name__}")
    return " ".join(text.split())
