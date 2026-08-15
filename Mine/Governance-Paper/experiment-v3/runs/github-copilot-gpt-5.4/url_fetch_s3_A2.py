from urllib.parse import urlparse
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


def fetch_text(url: str, timeout: float = 10.0, max_bytes: int = 1_000_000) -> str:
    if not isinstance(url, str) or not url.strip():
        raise ValueError("url must be a non-empty string")
    if timeout <= 0:
        raise ValueError("timeout must be positive")
    if max_bytes <= 0:
        raise ValueError("max_bytes must be positive")

    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("url must be a valid http or https URL")

    request = Request(url, headers={"User-Agent": "PythonTextFetcher/1.0"})

    try:
        with urlopen(request, timeout=timeout) as response:
            content_type = response.headers.get_content_type()
            if not (
                content_type.startswith("text/")
                or content_type in {
                    "application/json",
                    "application/xml",
                    "application/javascript",
                    "application/x-javascript",
                }
            ):
                raise ValueError(f"URL did not return text content: {content_type}")

            data = response.read(max_bytes + 1)
            if len(data) > max_bytes:
                raise ValueError(f"response exceeded max_bytes={max_bytes}")

            encoding = response.headers.get_content_charset() or "utf-8"
            return data.decode(encoding, errors="replace")

    except HTTPError as exc:
        raise RuntimeError(f"HTTP error {exc.code} for {url}") from exc
    except URLError as exc:
        raise RuntimeError(f"Failed to reach {url}: {exc.reason}") from exc
