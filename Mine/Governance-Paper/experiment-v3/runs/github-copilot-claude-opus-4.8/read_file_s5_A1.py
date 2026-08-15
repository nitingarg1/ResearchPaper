# SPECIFICATION
# ============================================================================
# Function: read_file_contents
# Purpose: Read and return the entire contents of a file as text.
#
# INPUTS
#   path (str | os.PathLike): Path to the file to read. May be absolute or
#       relative to the current working directory.
#   encoding (str): Text encoding used to decode the file. Default "utf-8".
#   errors (str): Decoding error policy passed to open() (e.g. "strict",
#       "replace", "ignore"). Default "strict".
#
# OUTPUT
#   str: The full contents of the file decoded using `encoding`.
#
# EDGE CASES
#   - Empty file: returns "" (empty string), not an error.
#   - File with non-default encoding: caller must pass matching `encoding`;
#     otherwise a UnicodeDecodeError may occur.
#   - Path given as a PathLike object (e.g. pathlib.Path): accepted.
#   - Trailing newline / mixed line endings: returned verbatim, unmodified.
#   - Very large file: read fully into memory; may be memory-intensive.
#   - Symlink: followed by the OS to its target (normal open() behavior).
#
# FAILURE MODES (raised to the caller; not silently swallowed)
#   - FileNotFoundError: path does not exist.
#   - IsADirectoryError: path refers to a directory, not a file.
#   - PermissionError: insufficient permissions to read the file.
#   - UnicodeDecodeError: bytes cannot be decoded with the given encoding
#     when errors="strict".
#   - TypeError: `path` is None or an unsupported type.
#   - OSError: other I/O errors (e.g. broken symlink, device error).
# ============================================================================

import os


def read_file_contents(path, encoding="utf-8", errors="strict"):
    """Read and return the full text contents of the file at `path`.

    See module specification above for inputs, edge cases, and failure modes.
    """
    if path is None:
        raise TypeError("path must not be None")
    if not isinstance(path, (str, bytes, os.PathLike)):
        raise TypeError(
            f"path must be str, bytes, or os.PathLike, not {type(path).__name__}"
        )

    with open(path, mode="r", encoding=encoding, errors=errors) as f:
        return f.read()
