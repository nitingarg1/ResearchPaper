"""Save uploaded file objects to disk (variant 7)."""

import shutil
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


def save_uploaded_file(
    upload: Union[BinaryIO, object],
    destination_dir: Union[str, Path],
    *,
    filename: str | None = None,
    chunk_size: int = 65536,
    overwrite: bool = False,
) -> Path:
    """Save an uploaded file to destination_dir and return the saved path."""
    dest_dir = Path(destination_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)

    stream = _get_stream(upload)
    dest_path = dest_dir / _get_filename(upload, filename)

    if dest_path.exists() and not overwrite:
        raise FileExistsError(f"File already exists: {dest_path.name}")

    with dest_path.open("wb") as out:
        shutil.copyfileobj(stream, out, length=chunk_size)

    if hasattr(stream, "seek"):
        stream.seek(0)

    return dest_path.resolve()
