# Specification:
# Inputs:
# - path: str | bytes | os.PathLike, the file path to read.
# - encoding: str, text encoding used to decode the file contents (default: "utf-8").
#
# Edge cases:
# - Empty file: returns an empty string.
# - Relative or absolute paths: both are accepted.
# - Large files: reads the entire file into memory and returns it as one string.
#
# Failure modes:
# - FileNotFoundError: raised if the path does not exist.
# - IsADirectoryError: raised if the path points to a directory.
# - PermissionError: raised if the file cannot be read.
# - UnicodeDecodeError: raised if the file cannot be decoded with the given encoding.
# - OSError: raised for other OS-level read errors.

from os import PathLike


def read_file_contents(path: str | bytes | PathLike, encoding: str = "utf-8") -> str:
    with open(path, "r", encoding=encoding) as file:
        return file.read()
