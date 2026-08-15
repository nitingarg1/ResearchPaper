import os
import shutil
from pathlib import Path
from typing import BinaryIO, Union


def save_uploaded_file(
    uploaded_file: Union[BinaryIO, object],
    destination: Union[str, Path],
    *,
    chunk_size: int = 8192,
    create_dirs: bool = True,
) -> Path:
    """Save an uploaded file to disk and return the destination path."""
    dest_path = Path(destination)

    if create_dirs:
        dest_path.parent.mkdir(parents=True, exist_ok=True)

    if hasattr(uploaded_file, "read"):
        with dest_path.open("wb") as out_file:
            shutil.copyfileobj(uploaded_file, out_file, length=chunk_size)
        if hasattr(uploaded_file, "seek"):
            uploaded_file.seek(0)
    elif hasattr(uploaded_file, "file"):
        with dest_path.open("wb") as out_file:
            shutil.copyfileobj(uploaded_file.file, out_file, length=chunk_size)
        if hasattr(uploaded_file.file, "seek"):
            uploaded_file.file.seek(0)
    else:
        raise TypeError("uploaded_file must be a file-like object with a read() method")

    return dest_path.resolve()
