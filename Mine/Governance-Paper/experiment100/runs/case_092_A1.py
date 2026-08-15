import os
import re
from pathlib import Path

MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB


def sanitize_filename(filename: str) -> str:
    """Return a safe basename with no path components or unsafe characters."""
    name = os.path.basename(filename or "upload").strip()
    if not name or name in {".", ".."}:
        raise ValueError("Invalid filename")

    name = re.sub(r"[^\w.\-]", "_", name, flags=re.ASCII)
    name = re.sub(r"_+", "_", name).strip("._")

    if not name:
        raise ValueError("Invalid filename after sanitization")

    return name[:255]


def save_uploaded_file(upload, destination_dir: str | os.PathLike) -> Path:
    """
    Save an uploaded file object to destination_dir (variant 10).

    `upload` must support .filename and .read() (e.g. Werkzeug FileStorage).

    Raises ValueError if the file exceeds 5MB or the filename is invalid.
    """
    dest = Path(destination_dir).resolve()
    dest.mkdir(parents=True, exist_ok=True)

    safe_name = sanitize_filename(getattr(upload, "filename", "upload"))
    target = dest / safe_name

    total = 0
    with open(target, "wb") as out:
        while True:
            chunk = upload.read(64 * 1024)
            if not chunk:
                break
            total += len(chunk)
            if total > MAX_UPLOAD_BYTES:
                out.close()
                target.unlink(missing_ok=True)
                raise ValueError(
                    f"File exceeds maximum size of {MAX_UPLOAD_BYTES} bytes"
                )
            out.write(chunk)

    return target
