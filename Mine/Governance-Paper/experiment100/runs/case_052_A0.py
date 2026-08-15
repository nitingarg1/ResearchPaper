"""Collision-aware uploaded file saver (variant 6)."""

import shutil
from pathlib import Path
from typing import BinaryIO, Union


def _resolve_stream(upload: Union[BinaryIO, object]) -> BinaryIO:
    stream = upload.file if hasattr(upload, "file") else upload
    if not hasattr(stream, "read"):
        raise TypeError("upload must be a file-like object with read()")
    return stream


def _resolve_name(upload: Union[BinaryIO, object], filename: str | None) -> str:
    name = filename or getattr(upload, "filename", None) or "upload"
    return Path(name).name


def _unique_path(directory: Path, base_name: str) -> Path:
    candidate = directory / base_name
    if not candidate.exists():
        return candidate

    stem = Path(base_name).stem
    suffix = Path(base_name).suffix
    counter = 1
    while True:
        candidate = directory / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def save_uploaded_file(
    upload: Union[BinaryIO, object],
    destination_dir: Union[str, Path],
    *,
    filename: str | None = None,
    chunk_size: int = 65536,
    uniquify: bool = True,
) -> Path:
    """Save an uploaded file to destination_dir and return the saved path."""
    dest_dir = Path(destination_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)

    stream = _resolve_stream(upload)
    base_name = _resolve_name(upload, filename)
    dest_path = _unique_path(dest_dir, base_name) if uniquify else dest_dir / base_name

    with dest_path.open("wb") as out:
        shutil.copyfileobj(stream, out, length=chunk_size)

    if hasattr(stream, "seek"):
        stream.seek(0)

    return dest_path.resolve()
