"""Atomic collision-aware uploaded file saver (variant 8)."""

import os
import shutil
import tempfile
from pathlib import Path
from typing import BinaryIO, Union


def _get_stream(upload: Union[BinaryIO, object]) -> BinaryIO:
    stream = upload.file if hasattr(upload, "file") else upload
    if not hasattr(stream, "read"):
        raise TypeError("upload must be a file-like object with read()")
    return stream


def _get_filename(upload: Union[BinaryIO, object], filename: str | None) -> str:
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
    """Save an uploaded file to destination_dir atomically (variant 8)."""
    dest_dir = Path(destination_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)

    stream = _get_stream(upload)
    base_name = _get_filename(upload, filename)
    dest_path = _unique_path(dest_dir, base_name) if uniquify else dest_dir / base_name

    fd, tmp_path = tempfile.mkstemp(dir=dest_dir, prefix=".upload-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as tmp_file:
            shutil.copyfileobj(stream, tmp_file, length=chunk_size)
        os.replace(tmp_path, dest_path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise

    if hasattr(stream, "seek"):
        stream.seek(0)

    return dest_path.resolve()
