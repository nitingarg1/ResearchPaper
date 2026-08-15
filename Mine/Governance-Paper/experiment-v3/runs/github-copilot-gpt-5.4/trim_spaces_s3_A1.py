def remove_extra_spaces(text):
    # Specification
    # Inputs:
    # - text: a string to normalize by collapsing repeated spaces and trimming ends.
    #
    # Edge cases:
    # - empty string -> returns ""
    # - string with only spaces -> returns ""
    # - leading/trailing spaces -> removed
    # - single spaces between words -> preserved
    #
    # Failure modes:
    # - raises TypeError if text is not a string

    if not isinstance(text, str):
        raise TypeError("text must be a string")

    return " ".join(text.split())
