from pathlib import Path


# Specification:
# Inputs:
# - path: str or Path-like object pointing to a file to read.
# - encoding: text encoding used to decode the file contents; defaults to "utf-8".
#
# Edge cases:
# - If the file is empty, return an empty string.
# - If path is a Path object, it should still work.
# - If the file contains newlines or other whitespace, preserve them exactly.
#
# Failure modes:
# - Raise TypeError if path is None.
# - Raise FileNotFoundError if the file does not exist.
# - Raise IsADirectoryError if path points to a directory.
# - Raise PermissionError if the file cannot be read.
# - Raise UnicodeDecodeError if the file cannot be decoded with the given encoding.
def read_file_contents(path, encoding="utf-8"):
    if path is None:
        raise TypeError("path cannot be None")

    return Path(path).read_text(encoding=encoding)
