from pathlib import Path
from typing import Union


def read_file_contents(path: Union[str, Path], encoding: str = "utf-8") -> str:
    file_path = Path(path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    if not file_path.is_file():
        raise IsADirectoryError(f"Not a file: {file_path}")

    try:
        with file_path.open("r", encoding=encoding) as file:
            return file.read()
    except UnicodeDecodeError as exc:
        raise ValueError(
            f"Could not decode file {file_path} with encoding '{encoding}'"
        ) from exc
    except PermissionError as exc:
        raise PermissionError(f"Permission denied: {file_path}") from exc
