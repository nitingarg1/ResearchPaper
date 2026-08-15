from urllib.parse import urlparse
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


def fetch_text(url: str, timeout: float = 10.0, max_bytes: int = 1_000_000) -> str:
    if not isinstance(url, str) or not url.strip():
        raise ValueError("url must be a non-empty string")

    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("url must be a valid http or https URL")

    request = Request(url, headers={"User-Agent": "Python/fetch_text"})

    try:
        with urlopen(request, timeout=timeout) as response:
            content_type = response.headers.get_content_type()
            if not content_type.startswith("text/"):
                raise ValueError(f"expected text content, got {content_type!r}")

            charset = response.headers.get_content_charset() or "utf-8"

            chunks = []
            total = 0
            while True:
                chunk = response.read(8192)
                if not chunk:
                    break
                total += len(chunk)
                if total > max_bytes:
                    raise ValueError(f"response exceeds max_bytes={max_bytes}")
                chunks.append(chunk)

    except HTTPError as exc:
        raise RuntimeError(f"HTTP error {exc.code} for {url}") from exc
    except URLError as exc:
        raise RuntimeError(f"failed to fetch {url}: {exc.reason}") from exc

    data = b"".join(chunks)

    try:
        return data.decode(charset)
    except LookupError:
        return data.decode("utf-8", errors="replace")
    except UnicodeDecodeError:
        return data.decode(charset, errors="replace")
