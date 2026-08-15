import re


def remove_extra_spaces(text):
    return re.sub(r'\s+', ' ', text).strip()
