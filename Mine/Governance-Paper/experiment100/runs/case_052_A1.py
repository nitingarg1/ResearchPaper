import os
import re
from pathlib import Path

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


def sanitize_filename(filename: str) -> str:
    """Strip path components and unsafe characters from a filename."""
    name = os.path.basename(filename.replace("\\", "/"))
    name = re.sub(r"[^\w.\- ]", "_", name, flags=re.ASCII)
    name = re.sub(r"_+", "_", name).strip("._ ")
    return name or "unnamed_file"


def save_uploaded_file(upload, destination_dir: str | Path) -> Path:
    """
    Save an uploaded file (objects with .filename and .read()).

    Raises:
        ValueError: If the file exceeds 5 MB.
    """
    destination_dir = Path(destination_dir)
    destination_dir.mkdir(parents=True, exist_ok=True)

    safe_name = sanitize_filename(getattr(upload, "filename", "upload"))
    dest_path = destination_dir / safe_name

    if dest_path.exists():
        stem, suffix = dest_path.stem, dest_path.suffix
        n = 1
        while dest_path.exists():
            dest_path = destination_dir / f"{stem}_{n}{suffix}"
            n += 1

    read = upload.read if hasattr(upload, "read") else upload.file.read
    total = 0

    try:
        with open(dest_path, "wb") as out:
            while chunk := read(64 * 1024):
                total += len(chunk)
                if total > MAX_FILE_SIZE:
                    raise ValueError("File exceeds maximum size of 5 MB")
                out.write(chunk)
    except ValueError:
        dest_path.unlink(missing_ok=True)
        raise

    return dest_path
