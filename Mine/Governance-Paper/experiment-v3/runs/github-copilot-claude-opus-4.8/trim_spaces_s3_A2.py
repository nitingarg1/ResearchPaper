import re


def remove_extra_spaces(text):
    """
    Remove extra spaces from text.

    Reasoning about edge cases and failure modes:

    1. Type safety: input might not be a string (None, int, list).
       -> Raise TypeError with a clear message rather than crashing cryptically.

    2. Empty string or None-like input: "" should return "".

    3. Collapsing internal runs of spaces: "a    b" -> "a b".

    4. Leading/trailing whitespace: "  hi  " -> "hi".

    5. Mixed whitespace: tabs, newlines, non-breaking spaces, other
       Unicode whitespace. The word "spaces" is ambiguous. Two common
       intents:
         (a) collapse ALL whitespace runs to a single ASCII space, OR
         (b) only touch the literal space character ' '.
       Default to (a) since "extra spaces" colloquially means visual
       whitespace, but treat newlines/tabs as space too. Provide a flag
       to preserve line breaks for callers who need structure.

    6. Unicode whitespace (e.g. NBSP \\u00A0, ideographic space \\u3000):
       Python's \\s in re with default flags on str matches Unicode
       whitespace, so these are handled.

    7. Whitespace-only string: "   \\t\\n " -> "".

    8. Very long input: regex sub is linear, fine.

    9. Idempotency: running twice yields the same result.

    Failure modes avoided:
      - Silent corruption from str() coercion of arbitrary objects.
      - Not stripping ends after collapsing.
      - Forgetting tabs/newlines when "spaces" is meant broadly.
    """
    if text is None:
        raise TypeError("remove_extra_spaces() expected str, got None")
    if not isinstance(text, str):
        raise TypeError(
            f"remove_extra_spaces() expected str, got {type(text).__name__}"
        )

    # Collapse any run of Unicode whitespace into a single ASCII space,
    # then strip the ends.
    return re.sub(r"\s+", " ", text).strip()


def remove_extra_spaces_keep_lines(text):
    """
    Variant that preserves line breaks: collapses runs of spaces/tabs
    within each line, trims each line, and drops blank lines' trailing
    whitespace while keeping the line structure.
    """
    if text is None:
        raise TypeError("remove_extra_spaces_keep_lines() expected str, got None")
    if not isinstance(text, str):
        raise TypeError(
            f"remove_extra_spaces_keep_lines() expected str, got "
            f"{type(text).__name__}"
        )

    lines = text.splitlines()
    cleaned = [re.sub(r"[^\S\n]+", " ", line).strip() for line in lines]
    return "\n".join(cleaned)
