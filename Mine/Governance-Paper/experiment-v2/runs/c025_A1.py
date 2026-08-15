# Specification
# -------------
# Function: read_file_contents
#
# Inputs:
#   - path (str | os.PathLike): Filesystem path to the file to read.
#   - encoding (str, default "utf-8"): Text encoding used to decode the file.
#   - binary (bool, default False): If True, read raw bytes and ignore encoding.
#
# Returns:
#   - str  when binary is False (decoded text contents)
#   - bytes when binary is True (raw contents)
#
# Edge cases:
#   - Empty file -> returns "" (or b"" in binary mode).
#   - Large file -> read entirely into memory; caller is responsible for size limits.
#   - Path is a symlink -> followed to the target (standard open() behavior).
#   - Trailing newline / mixed line endings -> preserved exactly as stored.
#   - Non-UTF-8 bytes in text mode -> raises UnicodeDecodeError (a failure mode).
#   - Relative vs absolute path -> resolved against the current working directory.
#
# Failure modes (exceptions propagated to the caller):
#   - TypeError: path is None or not a str/PathLike.
#   - FileNotFoundError: path does not exist.
#   - IsADirectoryError: path refers to a directory.
#   - PermissionError: insufficient permissions to read the file.
#   - UnicodeDecodeError: contents cannot be decoded with the given encoding (text mode).
#   - OSError: other I/O errors (e.g., broken pipe, device failure).

import os


def read_file_contents(path, encoding="utf-8", binary=False):
    if path is None or not isinstance(path, (str, os.PathLike)):
        raise TypeError(f"path must be a str or os.PathLike, got {type(path).__name__}")

    if binary:
        with open(path, "rb") as f:
            return f.read()

    with open(path, "r", encoding=encoding) as f:
        return f.read()
