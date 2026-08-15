from pathlib import Path
from typing import Union


def read_file_contents(
    file_path: Union[str, Path],
    encoding: str = "utf-8",
    binary: bool = False,
) -> Union[str, bytes]:
    """Read and return the contents of a file.

    Edge cases / failure modes considered:
    - Path may be str or Path -> normalize via Path.
    - Path may not exist -> FileNotFoundError (explicit message).
    - Path may be a directory, not a file -> IsADirectoryError.
    - No read permission -> PermissionError.
    - Wrong/invalid encoding for text mode -> UnicodeDecodeError.
    - Binary data that isn't valid text -> allow binary=True to read bytes.
    - Empty file -> returns "" (or b"") without error.
    - Large files: read fully (caller's responsibility); for streaming, use a
      different API. Documented here as a known limitation.
    - File modified/removed between check and open -> avoid TOCTOU by letting
      open() raise rather than pre-checking existence.
    - Symlink loops / OS-level errors -> propagate as OSError.
    """
    path = Path(file_path)

    mode = "rb" if binary else "r"
    open_kwargs = {} if binary else {"encoding": encoding}

    try:
        with path.open(mode, **open_kwargs) as f:
            return f.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"No such file: {path!s}") from None
    except IsADirectoryError:
        raise IsADirectoryError(f"Path is a directory, not a file: {path!s}") from None
    except PermissionError:
        raise PermissionError(f"Permission denied reading file: {path!s}") from None
