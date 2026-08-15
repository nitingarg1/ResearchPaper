# Specification
# -------------
# Function: read_file_contents
#
# Purpose:
#   Read a text file from disk and return its entire contents as a string.
#
# Inputs:
#   path (str | os.PathLike): Path to the file to read. May be relative or absolute.
#   encoding (str): Text encoding used to decode the file. Defaults to "utf-8".
#   errors (str): Decoding error policy passed to open() (e.g. "strict",
#                 "replace", "ignore"). Defaults to "strict".
#
# Returns:
#   str: The full contents of the file.
#
# Edge cases:
#   - Empty file: returns an empty string "".
#   - File with only whitespace/newlines: returned verbatim, not stripped.
#   - Very large file: read fully into memory; caller is responsible for size.
#   - Path is a symlink: followed to its target (standard open() behavior).
#   - Non-default encoding: caller may override via encoding/errors.
#   - Bytes that are invalid for the chosen encoding: behavior governed by
#     `errors` ("strict" raises, "replace"/"ignore" tolerate them).
#
# Failure modes (exceptions propagated to the caller):
#   - TypeError: path is None or not a str/PathLike.
#   - FileNotFoundError: the file does not exist.
#   - IsADirectoryError: the path refers to a directory, not a file.
#   - PermissionError: the process lacks read permission.
#   - UnicodeDecodeError: file cannot be decoded with encoding when errors="strict".
#   - OSError: other I/O errors (e.g. broken symlink, device error).
#   The file handle is always closed, even if an error occurs, via `with`.

import os


def read_file_contents(path, encoding="utf-8", errors="strict"):
    if not isinstance(path, (str, os.PathLike)):
        raise TypeError(
            f"path must be a str or os.PathLike, got {type(path).__name__}"
        )
    with open(path, "r", encoding=encoding, errors=errors) as f:
        return f.read()
