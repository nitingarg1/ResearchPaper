# Specification
# -------------
# Function: read_file_contents
#
# Inputs:
#   - path (str | os.PathLike): Filesystem path to the file to read.
#   - encoding (str, optional): Text encoding to decode the file. Default "utf-8".
#       If set to None, the file is read in binary mode and bytes are returned.
#   - errors (str, optional): How decoding errors are handled (e.g. "strict",
#       "replace", "ignore"). Default "strict". Ignored in binary mode.
#
# Returns:
#   - str: The full file contents when reading in text mode.
#   - bytes: The full file contents when encoding is None (binary mode).
#
# Edge cases:
#   - Empty file: returns "" (text mode) or b"" (binary mode).
#   - Path is a PathLike object rather than a str: accepted and handled.
#   - Large files: read fully into memory; caller must have sufficient memory.
#   - File without a trailing newline: returned as-is, no newline appended.
#   - Symlinks: followed to their target (standard open() behavior).
#
# Failure modes (exceptions propagated to the caller):
#   - FileNotFoundError: path does not exist.
#   - IsADirectoryError: path refers to a directory, not a file.
#   - PermissionError: insufficient permissions to read the file.
#   - UnicodeDecodeError: bytes cannot be decoded with the given encoding
#       (only in text mode with errors="strict").
#   - OSError: other OS-level failures (e.g. I/O error, too many open files).
#   - TypeError: path is not a str/PathLike or is None.

import os


def read_file_contents(path, encoding="utf-8", errors="strict"):
    if path is None:
        raise TypeError("path must not be None")
    if not isinstance(path, (str, os.PathLike)):
        raise TypeError("path must be a str or os.PathLike object")

    if encoding is None:
        # Binary mode: return raw bytes.
        with open(path, "rb") as f:
            return f.read()

    # Text mode: decode using the given encoding and error policy.
    with open(path, "r", encoding=encoding, errors=errors) as f:
        return f.read()
