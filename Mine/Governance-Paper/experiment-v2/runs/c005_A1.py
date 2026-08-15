# SPECIFICATION
# ----------------------------------------------------------------------
# Function: read_file_contents
#
# Purpose:
#   Read the entire contents of a text file and return it as a string.
#
# Inputs:
#   - path (str | os.PathLike): Path to the file to read.
#   - encoding (str): Text encoding to use. Default "utf-8".
#   - errors (str): How encoding/decoding errors are handled
#                   (e.g. "strict", "ignore", "replace"). Default "strict".
#
# Returns:
#   - str: The full contents of the file.
#
# Edge cases:
#   - Empty file              -> returns "" (empty string).
#   - File with only newlines -> returned verbatim, no stripping.
#   - Large files             -> read fully into memory; caller must ensure
#                                the file fits in available memory.
#   - Trailing newline        -> preserved exactly as stored on disk.
#   - Non-UTF-8 content        -> decoded per `encoding`/`errors` arguments.
#   - Symlinks                 -> followed to the target file (OS default).
#
# Failure modes (raised exceptions):
#   - TypeError          : if `path` is None or not a str/PathLike.
#   - FileNotFoundError  : if the file does not exist.
#   - IsADirectoryError  : if `path` points to a directory.
#   - PermissionError    : if the process lacks read permission.
#   - UnicodeDecodeError : if content can't be decoded and errors="strict".
#   - OSError            : for other I/O failures (e.g. broken pipe, I/O error).
# ----------------------------------------------------------------------

import os


def read_file_contents(path, encoding="utf-8", errors="strict"):
    if path is None or not isinstance(path, (str, os.PathLike)):
        raise TypeError(
            f"path must be a str or os.PathLike, got {type(path).__name__}"
        )

    with open(path, mode="r", encoding=encoding, errors=errors) as f:
        return f.read()
