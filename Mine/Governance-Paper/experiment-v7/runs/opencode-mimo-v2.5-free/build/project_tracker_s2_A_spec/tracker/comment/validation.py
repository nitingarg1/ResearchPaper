from tracker.validation import validate_non_empty_string


def validate_comment_text(text: str) -> str:
    return validate_non_empty_string(text, "Comment text")
