from pathlib import Path
from typing import Union


def read_file_contents(
    path: Union[str, Path],
    *,
    encoding: str = "utf-8",
    errors: str = "strict",
) -> str:
    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(f"File does not exist: {path}")
    if not path.is_file():
        raise IsADirectoryError(f"Path is not a file: {path}")

    try:
        return path.read_text(encoding=encoding, errors=errors)
    except PermissionError:
        raise PermissionError(f"Permission denied: {path}")
    except UnicodeDecodeError as exc:
        raise UnicodeDecodeError(
            exc.encoding, exc.object, exc.start, exc.end,
            f"Could not decode file {path}: {exc.reason}"
        ) from exc
    except OSError as exc:
        raise OSError(f"Failed to read file {path}: {exc}") from exc
