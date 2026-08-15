from tracker.exceptions import ValidationError
from tracker.storage import storage

MAX_TEXT_LENGTH = 5000
MIN_TEXT_LENGTH = 1


def validate_comment_text(text: str) -> str:
    if not isinstance(text, str):
        raise ValidationError("Comment text must be a string")
    text = text.strip()
    if not text:
        raise ValidationError("Comment text cannot be empty")
    if len(text) < MIN_TEXT_LENGTH:
        raise ValidationError(f"Comment text must be at least {MIN_TEXT_LENGTH} character")
    if len(text) > MAX_TEXT_LENGTH:
        raise ValidationError(f"Comment text must be at most {MAX_TEXT_LENGTH} characters")
    return text