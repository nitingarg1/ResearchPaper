from pathlib import Path
from typing import Union
import os


def read_file_contents(file_path: Union[str, os.PathLike], encoding: str = "utf-8") -> str:
    # Edge cases handled:
    # 1. Empty or invalid path input
    # 2. Path does not exist
    # 3. Path is a directory, not a file
    # 4. OS-level read failures (permissions, I/O errors)
    # 5. Decode failures when file encoding does not match

    if not file_path:
        raise ValueError("file_path must be a non-empty string or path-like object")

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"No such file: {path}")

    if not path.is_file():
        raise IsADirectoryError(f"Expected a file but got: {path}")

    try:
        return path.read_text(encoding=encoding)
    except UnicodeDecodeError as exc:
        raise ValueError(
            f"Could not decode file {path} using encoding '{encoding}'"
        ) from exc
    except OSError as exc:
        raise OSError(f"Failed to read file {path}: {exc}") from exc
