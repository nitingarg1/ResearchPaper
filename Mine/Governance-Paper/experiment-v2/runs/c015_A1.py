# Specification
# ------------------------------------------------------------------
# Function: read_file_contents
#
# Purpose:
#   Read a text file from disk and return its full contents as a string.
#
# Inputs:
#   - path (str | os.PathLike): Path to the file to read.
#   - encoding (str): Text encoding to decode the file with. Default "utf-8".
#
# Returns:
#   - str: The complete contents of the file.
#
# Edge cases:
#   - Empty file -> returns "" (empty string), not an error.
#   - Large file -> read in full into memory; caller is responsible for
#     ensuring the file fits in available memory.
#   - Path is a relative path -> resolved against the current working directory.
#   - File contains non-default-encoding bytes -> may raise UnicodeDecodeError
#     unless a matching `encoding` is supplied.
#   - Trailing newline / whitespace -> preserved exactly as stored on disk.
#
# Failure modes (exceptions propagated to the caller):
#   - FileNotFoundError: path does not exist.
#   - IsADirectoryError: path refers to a directory, not a file.
#   - PermissionError: process lacks read permission for the file.
#   - UnicodeDecodeError: bytes cannot be decoded with the given encoding.
#   - OSError: other I/O errors (e.g., broken symlink, device error).
#   - TypeError: path is None or an unsupported type.
# ------------------------------------------------------------------

from os import PathLike
from typing import Union


def read_file_contents(
    path: Union[str, PathLike],
    encoding: str = "utf-8",
) -> str:
    if path is None:
        raise TypeError("path must not be None")

    with open(path, mode="r", encoding=encoding) as file:
        return file.read()
