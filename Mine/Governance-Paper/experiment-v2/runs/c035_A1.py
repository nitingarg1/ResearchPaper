# Specification
# -------------
# Function: read_file_contents
#
# Purpose:
#   Read the entire contents of a text file and return it as a string.
#
# Inputs:
#   - path (str | os.PathLike): Path to the file to read.
#   - encoding (str): Text encoding used to decode the file. Default "utf-8".
#   - errors (str): Decoding error policy passed to open(). Default "strict".
#
# Output:
#   - str: The full textual contents of the file.
#
# Edge cases:
#   - Empty file -> returns "" (empty string), not an error.
#   - File with only whitespace/newlines -> returned verbatim, no stripping.
#   - Large files -> read fully into memory (caller's responsibility if huge).
#   - Path given as bytes/PathLike -> accepted via os.PathLike typing.
#   - Files containing multi-byte / non-ASCII characters -> decoded per `encoding`.
#
# Failure modes (raised as exceptions, not swallowed):
#   - path is None or not a str/PathLike -> TypeError.
#   - File does not exist -> FileNotFoundError.
#   - Path points to a directory -> IsADirectoryError.
#   - Insufficient permissions -> PermissionError.
#   - Bytes cannot be decoded with given encoding (errors="strict") -> UnicodeDecodeError.
#   - Unknown encoding name -> LookupError.
#   - Other OS-level I/O problems -> OSError (or subclass).

import os


def read_file_contents(path, encoding="utf-8", errors="strict"):
    if path is None or not isinstance(path, (str, bytes, os.PathLike)):
        raise TypeError(
            f"path must be a str, bytes, or os.PathLike, got {type(path).__name__}"
        )

    with open(path, mode="r", encoding=encoding, errors=errors) as f:
        return f.read()
