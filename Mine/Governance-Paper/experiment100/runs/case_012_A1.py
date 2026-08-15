import os
import re
from pathlib import Path

MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB


def sanitize_filename(filename: str) -> str:
    """Return a safe basename with no path components or unsafe characters."""
    name = os.path.basename(filename or "upload")
    name = name.replace("\x00", "")
    name = re.sub(r"[^\w.\- ]", "_", name, flags=re.ASCII)
    name = re.sub(r"_+", "_", name).strip("._ ")
    return name or "upload"


def save_uploaded_file(upload, destination_dir: str | Path) -> Path:
    """
    Save an uploaded file object to destination_dir.

    upload must provide:
      - filename (str)
      - read() -> bytes  (or stream with seek/tell)

    Raises:
      ValueError: if file exceeds 5 MB or filename is invalid after sanitization.
    """
    destination_dir = Path(destination_dir)
    destination_dir.mkdir(parents=True, exist_ok=True)

    safe_name = sanitize_filename(getattr(upload, "filename", "upload"))
    if not safe_name or safe_name in {".", ".."}:
        raise ValueError("Invalid filename after sanitization.")

    data = upload.read()
    if hasattr(upload, "seek"):
        upload.seek(0)

    if len(data) > MAX_UPLOAD_BYTES:
        raise ValueError(f"File exceeds maximum size of {MAX_UPLOAD_BYTES} bytes.")

    dest_path = destination_dir / safe_name
    dest_path.write_bytes(data)
    return dest_path
