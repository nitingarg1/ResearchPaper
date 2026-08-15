def remove_extra_spaces(text):
    # Inputs:
    # - text: a string to normalize by removing extra whitespace.
    #
    # Edge cases:
    # - Empty string returns an empty string.
    # - Strings containing only whitespace return an empty string.
    # - Leading and trailing whitespace are removed.
    # - Multiple spaces, tabs, or newlines between words are collapsed to one space.
    #
    # Failure modes:
    # - Raises TypeError if text is not a string.

    if not isinstance(text, str):
        raise TypeError("text must be a string")

    return " ".join(text.split())
