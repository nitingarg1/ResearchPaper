from pathlib import Path
from os import PathLike


def read_file_contents(file_path: str | PathLike[str], encoding: str = "utf-8") -> str:
    # Failure modes handled by explicit checks or allowed to raise clearly:
    # - empty/invalid path input
    # - path does not exist
    # - path points to a directory, not a file
    # - permission or decoding errors while reading
    if not file_path:
        raise ValueError("file_path must be a non-empty path")

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"No such file: {path}")

    if not path.is_file():
        raise IsADirectoryError(f"Expected a file but got: {path}")

    with path.open("r", encoding=encoding) as file:
        return file.read()
