from __future__ import annotations

import socket
from typing import Final
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

_DEFAULT_TIMEOUT: Final[float] = 10.0
_DEFAULT_MAX_BYTES: Final[int] = 1_000_000
_ALLOWED_CONTENT_TYPES: Final[tuple[str, ...]] = (
    "text/",
    "application/json",
    "application/xml",
    "application/javascript",
    "application/x-javascript",
    "application/xhtml+xml",
)


def fetch_text(url: str, timeout: float = _DEFAULT_TIMEOUT, max_bytes: int = _DEFAULT_MAX_BYTES) -> str:
    if not isinstance(url, str) or not url.strip():
        raise ValueError("url must be a non-empty string")
    if timeout <= 0:
        raise ValueError("timeout must be greater than 0")
    if max_bytes <= 0:
        raise ValueError("max_bytes must be greater than 0")

    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("url must start with http:// or https://")
    if not parsed.netloc:
        raise ValueError("url must include a hostname")

    request = Request(
        url,
        headers={
            "User-Agent": "PythonFetchText/1.0",
            "Accept": "text/*, application/json, application/xml;q=0.9, */*;q=0.1",
        },
    )

    try:
        with urlopen(request, timeout=timeout) as response:
            content_type = response.headers.get("Content-Type", "").lower()
            if content_type and not any(content_type.startswith(prefix) for prefix in _ALLOWED_CONTENT_TYPES):
                raise ValueError(f"URL does not appear to contain text content: {content_type}")

            data = response.read(max_bytes + 1)
            if len(data) > max_bytes:
                raise ValueError(f"response exceeds max_bytes limit ({max_bytes} bytes)")

            encoding = response.headers.get_content_charset() or "utf-8"
            return data.decode(encoding, errors="replace")

    except HTTPError as exc:
        raise RuntimeError(f"HTTP error {exc.code} while fetching {url}") from exc
    except URLError as exc:
        raise RuntimeError(f"Failed to fetch {url}: {exc.reason}") from exc
    except socket.timeout as exc:
        raise RuntimeError(f"Timed out while fetching {url}") from exc
