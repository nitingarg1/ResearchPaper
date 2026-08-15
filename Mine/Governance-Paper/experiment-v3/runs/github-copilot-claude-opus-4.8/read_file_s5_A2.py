from pathlib import Path
from typing import Union


def read_file_contents(
    file_path: Union[str, Path],
    encoding: str = "utf-8",
    binary: bool = False,
) -> Union[str, bytes]:
    """
    Read and return the contents of a file.

    Edge cases / failure modes considered:
    - Path is empty or None              -> ValueError
    - Path does not exist                -> FileNotFoundError
    - Path is a directory, not a file    -> IsADirectoryError
    - No read permission                 -> PermissionError
    - Wrong/invalid text encoding        -> UnicodeDecodeError (use binary=True)
    - Symlinks                           -> followed by default (Path.open behavior)
    - Large files                        -> caller's responsibility; read() loads all
    - Path with NUL bytes / invalid name -> ValueError from OS layer
    - Resource cleanup on error          -> handled by context manager ('with')

    Args:
        file_path: Path to the file (str or pathlib.Path).
        encoding: Text encoding to use when binary is False.
        binary: If True, read raw bytes; if False, read decoded text.

    Returns:
        File contents as str (text mode) or bytes (binary mode).

    Raises:
        ValueError, FileNotFoundError, IsADirectoryError,
        PermissionError, UnicodeDecodeError, OSError
    """
    if file_path is None:
        raise ValueError("file_path must not be None")

    path = Path(file_path)

    if str(path).strip() == "":
        raise ValueError("file_path must not be empty")

    if not path.exists():
        raise FileNotFoundError(f"No such file: {path!r}")

    if path.is_dir():
        raise IsADirectoryError(f"Path is a directory, not a file: {path!r}")

    if binary:
        with path.open("rb") as f:
            return f.read()

    with path.open("r", encoding=encoding) as f:
        return f.read()
