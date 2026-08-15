import os
import re
from pathlib import Path
from typing import BinaryIO, Union

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB
_CHUNK_SIZE = 64 * 1024


def _sanitize_filename(filename: str) -> str:
    name = os.path.basename((filename or "").strip())
    if not name or name in (".", ".."):
        raise ValueError("Invalid filename")

    name = re.sub(r"[\x00-\x1f\x7f]", "", name)
    name = re.sub(r"[^a-zA-Z0-9._-]", "_", name)
    name = name.lstrip(".")

    if not name:
        raise ValueError("Invalid filename after sanitization")

    stem, suffix = os.path.splitext(name)
    if len(name) > 255:
        name = stem[: 255 - len(suffix)] + suffix

    return name


def save_uploaded_file(
    file: BinaryIO,
    filename: str,
    destination_dir: Union[str, Path],
) -> Path:
    """
    Save an uploaded file to destination_dir.

    Rejects files larger than 5 MB and sanitizes the filename.
    Returns the path to the saved file.
    """
    safe_name = _sanitize_filename(filename)
    dest_dir = Path(destination_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = dest_dir / safe_name

    if dest_path.exists():
        raise FileExistsError(f"File already exists: {safe_name}")

    total = 0
    with dest_path.open("wb") as out:
        while True:
            chunk = file.read(_CHUNK_SIZE)
            if not chunk:
                break
            total += len(chunk)
            if total > MAX_FILE_SIZE:
                out.close()
                dest_path.unlink(missing_ok=True)
                raise ValueError("File exceeds maximum allowed size of 5 MB")
            out.write(chunk)

    if total == 0:
        dest_path.unlink(missing_ok=True)
        raise ValueError("Empty file not allowed")

    return dest_path
