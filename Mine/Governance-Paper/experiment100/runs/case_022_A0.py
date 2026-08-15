import shutil
from pathlib import Path
from typing import BinaryIO, Union


def save_uploaded_file(
    uploaded_file: Union[BinaryIO, object],
    destination_dir: Union[str, Path],
    *,
    filename: str | None = None,
    chunk_size: int = 8192,
) -> Path:
    """Save an uploaded file to destination_dir and return the saved path."""
    dest_dir = Path(destination_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)

    stream = uploaded_file.file if hasattr(uploaded_file, "file") else uploaded_file
    if not hasattr(stream, "read"):
        raise TypeError("uploaded_file must be a file-like object with read()")

    name = filename or getattr(uploaded_file, "filename", None) or "upload"
    dest_path = dest_dir / Path(name).name

    with dest_path.open("wb") as out_file:
        shutil.copyfileobj(stream, out_file, length=chunk_size)

    if hasattr(stream, "seek"):
        stream.seek(0)

    return dest_path.resolve()
