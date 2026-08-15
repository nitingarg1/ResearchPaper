def validate_comment_text(text: str) -> None:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Comment text must be a non-empty string.")
    if len(text) > 2000:
        raise ValueError("Comment text must be at most 2000 characters.")
