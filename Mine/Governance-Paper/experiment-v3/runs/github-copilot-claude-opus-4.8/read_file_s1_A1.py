# Specification
# -----------------------------------------------------------------------------
# Function: read_file_contents
#
# Purpose:
#   Read a text file from disk and return its entire contents as a string.
#
# Inputs:
#   - path (str | os.PathLike): Path to the file to read. May be relative or
#     absolute.
#   - encoding (str): Text encoding used to decode the file. Defaults to "utf-8".
#
# Returns:
#   - str: The full contents of the file decoded using `encoding`.
#
# Edge cases:
#   - Empty file: returns an empty string "".
#   - File containing only whitespace/newlines: returned verbatim, unaltered.
#   - Large files: read fully into memory; caller is responsible for ensuring
#     the file fits in available memory.
#   - Path is a symbolic link: followed to its target (standard open() behavior).
#   - Trailing newline: preserved exactly as stored; not stripped.
#   - Non-default encodings (e.g., "latin-1", "utf-16"): honored via `encoding`.
#
# Failure modes (exceptions raised):
#   - TypeError: if `path` is None or not a str/PathLike, or `encoding` is not a
#     str. Raised explicitly with a clear message.
#   - FileNotFoundError: if no file exists at `path`.
#   - IsADirectoryError: if `path` refers to a directory rather than a file.
#   - PermissionError: if the process lacks read permission for the file.
#   - UnicodeDecodeError: if the bytes cannot be decoded with `encoding`.
#   - OSError: for other I/O errors (e.g., broken symlink, I/O failure).
#
# Guarantees:
#   - The file handle is always closed, even if an error occurs mid-read,
#     because it is managed by a `with` context manager.
# -----------------------------------------------------------------------------

import os


def read_file_contents(path, encoding="utf-8"):
    if path is None or not isinstance(path, (str, os.PathLike)):
        raise TypeError(
            f"path must be a str or os.PathLike, got {type(path).__name__}"
        )
    if not isinstance(encoding, str):
        raise TypeError(
            f"encoding must be a str, got {type(encoding).__name__}"
        )

    with open(path, "r", encoding=encoding) as f:
        return f.read()
