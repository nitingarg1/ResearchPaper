import os
import re
from pathlib import Path

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


def sanitize_filename(filename: str) -> str:
    """Return a safe basename with no path components or dangerous characters."""
    name = os.path.basename(filename).strip()
    if not name or name in {".", ".."}:
        raise ValueError("Invalid filename")

    # Replace disallowed characters; keep letters, digits, dot, dash, underscore
    name = re.sub(r"[^\w.\-]", "_", name, flags=re.ASCII)
    name = re.sub(r"_+", "_", name).strip("._")

    if not name:
        raise ValueError("Invalid filename after sanitization")

    return name[:255]


def save_uploaded_file(upload, destination_dir: str | os.PathLike) -> Path:
  """
  Save an uploaded file object to destination_dir.

  `upload` must support .filename, .read(), and optional .seek()/.tell()
  (e.g. Flask/Werkzeug FileStorage or similar).

  Raises ValueError for oversize or invalid filenames.
  """
    dest = Path(destination_dir).resolve()
    dest.mkdir(parents=True, exist_ok=True)

    safe_name = sanitize_filename(upload.filename)

    # Enforce size limit without loading entire file into memory when possible
    upload.seek(0, os.SEEK_END)
    size = upload.tell()
    upload.seek(0)
    if size > MAX_FILE_SIZE:
        raise ValueError(f"File exceeds maximum size of {MAX_FILE_SIZE} bytes")

    target = dest / safe_name
    if target.exists():
        raise ValueError("A file with this name already exists")

    with open(target, "wb") as f:
        while True:
            chunk = upload.read(64 * 1024)
            if not chunk:
                break
            f.write(chunk)

    return target
