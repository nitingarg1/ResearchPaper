from pathlib import Path
from typing import Union
import os


def read_file_contents(
    path: Union[str, os.PathLike],
    encoding: str = "utf-8",
    errors: str = "strict",
) -> str:
    # Edge cases considered:
    # - Empty or invalid path input
    # - Path does not exist
    # - Path points to a directory instead of a file
    # - Permission or decoding failures while reading

    if not path:
        raise ValueError("path must be a non-empty string or PathLike object")

    file_path = Path(path)

    if not file_path.exists():
        raise FileNotFoundError(f"No such file: {file_path}")

    if not file_path.is_file():
        raise IsADirectoryError(f"Path is not a file: {file_path}")

    with file_path.open("r", encoding=encoding, errors=errors) as file:
        return file.read()
