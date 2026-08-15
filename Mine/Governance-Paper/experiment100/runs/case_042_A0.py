import os
import shutil
import tempfile
from pathlib import Path
from typing import BinaryIO, Union


def save_uploaded_file(
    upload: Union[BinaryIO, object],
    destination_dir: Union[str, Path],
    *,
    filename: str | None = None,
    chunk_size: int = 65536,
) -> Path:
    """Save an uploaded file to destination_dir with atomic replace (variant 5)."""
    dest_dir = Path(destination_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)

    stream = upload.file if hasattr(upload, "file") else upload
    if not hasattr(stream, "read"):
        raise TypeError("upload must be a file-like object with read()")

    name = filename or getattr(upload, "filename", None) or "upload"
    dest_path = dest_dir / Path(name).name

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
