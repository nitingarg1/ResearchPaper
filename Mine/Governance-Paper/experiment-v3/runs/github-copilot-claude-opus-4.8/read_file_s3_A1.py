# SPECIFICATION
# =============
#
# Function: read_file_contents
# Purpose:  Read a text file from disk and return its full contents as a string.
#
# INPUTS
# ------
# - path (str | os.PathLike): Filesystem path to the file to read. Required.
# - encoding (str): Text encoding used to decode the file. Default "utf-8".
# - errors (str): Decoding error policy passed to open() (e.g. "strict",
#                 "replace", "ignore"). Default "strict".
#
# OUTPUT
# ------
# - Returns the entire file contents as a single str.
#
# EDGE CASES
# ----------
# - Empty file: returns "" (empty string), not an error.
# - File with only whitespace/newlines: returned verbatim, unmodified.
# - Very large file: read fully into memory; caller is responsible for size.
# - Path given as a non-str PathLike (e.g. pathlib.Path): accepted and used.
# - Trailing newline / no trailing newline: preserved exactly as on disk.
# - Symlink: followed by the OS; the target's contents are returned.
# - Non-UTF-8 bytes under a strict policy: surfaces as a decode failure
#   (see FAILURE MODES); use errors="replace"/"ignore" to tolerate.
#
# FAILURE MODES (exceptions propagated to the caller)
# ---------------------------------------------------
# - path is None or not a str/PathLike    -> TypeError
# - path is an empty string               -> ValueError
# - File does not exist                   -> FileNotFoundError
# - Path exists but is a directory        -> IsADirectoryError
# - Insufficient permissions to read      -> PermissionError
# - Bytes cannot be decoded (strict)      -> UnicodeDecodeError
# - Other OS-level I/O problem            -> OSError
#
# DESIGN NOTES
# ------------
# - Uses a context manager to guarantee the file handle is closed even on error.
# - Does not catch-and-swallow exceptions; failures are explicit and actionable.

import os


def read_file_contents(path, encoding="utf-8", errors="strict"):
    if path is None or not isinstance(path, (str, os.PathLike)):
        raise TypeError(
            f"path must be a str or os.PathLike, got {type(path).__name__}"
        )
    if isinstance(path, str) and path == "":
        raise ValueError("path must not be an empty string")

    with open(path, mode="r", encoding=encoding, errors=errors) as f:
        return f.read()
