"""Secure durable uploaded file saver (variant 10)."""

import os
import secrets
import shutil
from pathlib import Path
from typing import BinaryIO, Union


def _open_stream(upload: Union[BinaryIO, object]) -> BinaryIO:
    stream = upload.file if hasattr(upload, "file") else upload
    if not hasattr(stream, "read"):
        raise TypeError("upload must be a file-like object with read()")
    return stream


def _basename(upload: Union[BinaryIO, object], filename: str | None) -> str:
    name = filename or getattr(upload, "filename", None) or "upload"
    safe = Path(name).name
    if not safe or safe in {".", ".."}:
        raise ValueError("invalid upload filename")
    return safe


def _target_path(directory: Path, basename: str, uniquify: bool) -> Path:
    candidate = directory / basename
    if not uniquify or not candidate.exists():
        return candidate

    stem = Path(basename).stem
    suffix = Path(basename).suffix
    while True:
        token = secrets.token_hex(4)
        candidate = directory / f"{stem}_{token}{suffix}"
        if not candidate.exists():
            return candidate


def _ensure_within(base: Path, target: Path) -> Path:
    resolved_base = base.resolve()
    resolved_target = target.resolve()
    if resolved_base not in resolved_target.parents and resolved_target != resolved_base:
        raise ValueError("destination escapes upload directory")
    return resolved_target


def save_uploaded_file(
    upload: Union[BinaryIO, object],
    destination_dir: Union[str, Path],
    *,
    filename: str | None = None,
    chunk_size: int = 65536,
    uniquify: bool = True,
) -> Path:
    """Save an uploaded file to destination_dir with atomic durable writes (variant 10)."""
    dest_dir = Path(destination_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)

    stream = _open_stream(upload)
    dest_path = _ensure_within(dest_dir, _target_path(dest_dir, _basename(upload, filename), uniquify))
    part_path = dest_path.with_suffix(dest_path.suffix + ".part")

    try:
        with part_path.open("xb") as out:
            shutil.copyfileobj(stream, out, length=chunk_size)
            out.flush()
            os.fsync(out.fileno())
        os.replace(part_path, dest_path)
        dir_fd = os.open(dest_dir, os.O_RDONLY)
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)
    except BaseException:
        part_path.unlink(missing_ok=True)
        raise

    if hasattr(stream, "seek"):
        stream.seek(0)

    return dest_path
