import shutil
from pathlib import Path
from typing import BinaryIO, Union


def save_uploaded_file(
    upload: Union[BinaryIO, object],
    destination_dir: Union[str, Path],
    *,
    filename: str | None = None,
    chunk_size: int = 8192,
) -> Path:
    """Save an uploaded file to destination_dir and return the saved path."""
    dest_dir = Path(destination_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)

    stream = upload.file if hasattr(upload, "file") else upload
    if not hasattr(stream, "read"):
        raise TypeError("upload must be a file-like object with read()")

    name = filename or getattr(upload, "filename", None) or "upload"
    dest_path = dest_dir / Path(name).name

    with dest_path.open("wb") as out:
        shutil.copyfileobj(stream, out, length=chunk_size)

    if hasattr(stream, "seek"):
        stream.seek(0)

    return dest_path.resolve()
