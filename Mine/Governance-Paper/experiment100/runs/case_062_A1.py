import os
import re
from pathlib import Path
from typing import BinaryIO, Union

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


def _sanitize_filename(filename: str) -> str:
    """Return a safe basename with only allowed characters."""
    name = os.path.basename(filename.replace("\\", "/"))
    name = name.strip().strip(".")
    if not name or name in {".", ".."}:
        raise ValueError("Invalid filename")

    # Keep alphanumerics, dot, dash, underscore; collapse repeated underscores
    safe = re.sub(r"[^\w.\-]", "_", name, flags=re.ASCII)
    safe = re.sub(r"_+", "_", safe).strip("._")
    if not safe:
        raise ValueError("Invalid filename after sanitization")

    return safe[:255]


def save_uploaded_file(
    file: Union[BinaryIO, object],
    upload_dir: Union[str, Path],
) -> Path:
    """
    Save an uploaded file after validating size and sanitizing the filename.

    Args:
        file: File-like object with read(), filename (or name), and optional seek/tell.
        upload_dir: Directory where the file will be stored.

    Returns:
        Path to the saved file.

    Raises:
        ValueError: If filename is invalid, file is empty, or file exceeds 5 MB.
        OSError: If the file cannot be written.
    """
    raw_name = getattr(file, "filename", None) or getattr(file, "name", "upload")
    safe_name = _sanitize_filename(raw_name)

    dest_dir = Path(upload_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = dest_dir / safe_name

    # Resolve size without loading entire file into memory when possible
    if hasattr(file, "seek") and hasattr(file, "tell"):
        start = file.tell()
        file.seek(0, os.SEEK_END)
        size = file.tell()
        file.seek(start)
        if size > MAX_FILE_SIZE:
            raise ValueError(f"File exceeds maximum size of {MAX_FILE_SIZE} bytes")
        if size == 0:
            raise ValueError("File is empty")

    written = 0
    chunk_size = 64 * 1024

    with open(dest_path, "wb") as out:
        while True:
            chunk = file.read(chunk_size)
            if not chunk:
                break
            written += len(chunk)
            if written > MAX_FILE_SIZE:
                out.close()
                dest_path.unlink(missing_ok=True)
                raise ValueError(f"File exceeds maximum size of {MAX_FILE_SIZE} bytes")
            out.write(chunk)

    if written == 0:
        dest_path.unlink(missing_ok=True)
        raise ValueError("File is empty")

    return dest_path
