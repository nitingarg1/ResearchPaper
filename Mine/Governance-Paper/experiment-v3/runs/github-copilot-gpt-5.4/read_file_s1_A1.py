# Specification:
# Inputs:
# - path: str or path-like object pointing to a file to read
# - encoding: text encoding used to decode the file contents (default: "utf-8")
#
# Edge cases:
# - The file may be empty; return an empty string
# - The path may be relative or absolute
# - The path may be a path-like object instead of a plain string
#
# Failure modes:
# - Raise FileNotFoundError if the file does not exist
# - Raise IsADirectoryError if the path points to a directory
# - Raise PermissionError if the file cannot be read
# - Raise UnicodeDecodeError if the file cannot be decoded with the given encoding
# - Propagate other OSError exceptions from the filesystem

from os import PathLike


def read_file_contents(path: str | PathLike[str], encoding: str = "utf-8") -> str:
    with open(path, "r", encoding=encoding) as file:
        return file.read()
