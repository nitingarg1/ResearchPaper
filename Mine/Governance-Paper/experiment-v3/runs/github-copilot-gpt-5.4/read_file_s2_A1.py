# Specification:
# Inputs:
# - path: str | bytes | os.PathLike value pointing to a readable text file.
# - encoding: optional text encoding used to decode the file contents; defaults to "utf-8".
#
# Edge cases:
# - Empty file: returns an empty string.
# - Large file: reads the full file into memory and returns it as one string.
# - Path may be relative or absolute.
#
# Failure modes:
# - Raises FileNotFoundError if the path does not exist.
# - Raises IsADirectoryError if the path points to a directory.
# - Raises PermissionError if the file cannot be read.
# - Raises UnicodeDecodeError if the file contents cannot be decoded with the given encoding.
# - Raises OSError for other underlying filesystem errors.

from os import PathLike


def read_file_contents(path: str | bytes | PathLike[str] | PathLike[bytes], encoding: str = "utf-8") -> str:
    with open(path, "r", encoding=encoding) as file:
        return file.read()
