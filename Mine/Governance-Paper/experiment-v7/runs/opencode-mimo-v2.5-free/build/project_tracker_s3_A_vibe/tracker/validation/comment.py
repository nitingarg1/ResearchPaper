def validate_comment_text(text):
    if not text or not isinstance(text, str) or not text.strip():
        raise ValueError("Comment text must be a non-empty string")
    return text.strip()
