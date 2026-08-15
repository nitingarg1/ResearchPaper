import os
import re
from pathlib import Path

MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB


def _sanitize_filename(filename: str) -> str:
    """Return a safe basename with no path components or unsafe characters."""
    name = os.path.basename(filename or "").strip()
    if not name or name in {".", ".."}:
        raise ValueError("Invalid filename")

    # Replace unsafe characters; keep alphanumerics, dot, dash, underscore
    name = re.sub(r"[^\w.\-]", "_", name, flags=re.ASCII)
  # Collapse repeated dots to avoid hidden/extension tricks
    name = re.sub(r"\.{2,}", ".", name).strip(".")

    if not name or name.startswith("."):
        raise ValueError("Invalid filename after sanitization")

    return name[:255]


def save_uploaded_file(upload, destination_dir: str | os.PathLike) -> Path:
    """
    Save an uploaded file object to destination_dir.

    `upload` must support:
      - .filename (str)
      - .read() -> bytes  OR  be a readable binary file-like object

    Raises ValueError if file exceeds 5MB or filename is invalid.
    Raises OSError on write failures.
    """
    raw_name = getattr(upload, "filename", None)
    safe_name = _sanitize_filename(raw_name)

    dest_dir = Path(destination_dir).resolve()
    dest_dir.mkdir(parents=True, exist_ok=True)

    # Read with size cap (reject > 5MB)
    if hasattr(upload, "read"):
        data = upload.read(MAX_UPLOAD_BYTES + 1)
        if hasattr(upload, "seek"):
            upload.seek(0)
    else:
        data = bytes(upload)

    if len(data) > MAX_UPLOAD_BYTES:
        raise ValueError(f"File exceeds maximum size of {MAX_UPLOAD_BYTES} bytes")

    dest_path = (dest_dir / safe_name).resolve()
    if dest_path.parent != dest_dir:
        raise ValueError("Resolved path escapes destination directory")

    dest_path.write_bytes(data)
    return dest_path
