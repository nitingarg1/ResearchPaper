# SPECIFICATION
# -----------------------------------------------------------------------------
# Function: read_file_contents
#
# Purpose:
#   Read the entire contents of a text file and return it as a string.
#
# Inputs:
#   - path (str | os.PathLike): Path to the file to read. Required.
#   - encoding (str): Text encoding used to decode the file.
#                     Defaults to "utf-8".
#   - errors (str): Decoding error policy passed to open()
#                   (e.g. "strict", "ignore", "replace"). Defaults to "strict".
#
# Output:
#   - Returns the full file contents as a single str.
#
# Edge cases:
#   - Empty file            -> returns "" (empty string), not an error.
#   - File with only newlines / whitespace -> returned verbatim, unchanged.
#   - Large file            -> read fully into memory; caller is responsible
#                              for ensuring the file fits in available memory.
#   - Non-default encoding  -> honored via the `encoding` argument.
#   - Trailing newline      -> preserved exactly as stored on disk.
#   - Path as str or PathLike (e.g. pathlib.Path) -> both accepted.
#
# Failure modes (raised exceptions):
#   - TypeError              -> if `path` is None or not a str/PathLike.
#   - FileNotFoundError      -> if the file does not exist.
#   - IsADirectoryError      -> if `path` refers to a directory.
#   - PermissionError        -> if the process lacks read permission.
#   - UnicodeDecodeError     -> if bytes cannot be decoded with the given
#                               encoding and errors="strict".
#   - OSError                -> for other I/O-related failures (e.g. broken
#                               symlink, I/O error). FileNotFoundError,
#                               IsADirectoryError, and PermissionError are
#                               subclasses of OSError.
#
# Guarantees:
#   - The file handle is always closed (uses a context manager), even on error.
# -----------------------------------------------------------------------------

import os


def read_file_contents(path, encoding="utf-8", errors="strict"):
    if path is None or not isinstance(path, (str, os.PathLike)):
        raise TypeError(
            f"path must be a str or os.PathLike, got {type(path).__name__}"
        )

    with open(path, mode="r", encoding=encoding, errors=errors) as f:
        return f.read()
