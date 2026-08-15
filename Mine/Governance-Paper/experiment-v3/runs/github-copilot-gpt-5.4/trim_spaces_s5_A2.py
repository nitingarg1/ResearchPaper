import re

def remove_extra_spaces(text: str) -> str:
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    return re.sub(r" {2,}", " ", text).strip(" ")
