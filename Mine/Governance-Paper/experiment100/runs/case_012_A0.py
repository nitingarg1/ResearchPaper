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

    stream = uploaded_file.file if hasattr(uploaded_file, "file") else uploaded_file
    if not hasattr(stream, "read"):
        raise TypeError("uploaded_file must be a file-like object with a read() method")

    with dest_path.open("wb") as out_file:
        shutil.copyfileobj(stream, out_file, length=chunk_size)

    if hasattr(stream, "seek"):
        stream.seek(0)

    return dest_path.resolve()
