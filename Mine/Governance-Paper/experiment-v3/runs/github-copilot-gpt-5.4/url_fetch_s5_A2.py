from urllib.parse import urlparse
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import socket


def fetch_text_from_url(url: str, timeout: float = 10.0, max_bytes: int = 1_000_000) -> str:
    if not isinstance(url, str) or not url.strip():
        raise ValueError("url must be a non-empty string")

    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("url must be a valid http or https URL")

    request = Request(
        parsed.geturl(),
        headers={
            "User-Agent": "PythonURLTextFetcher/1.0",
            "Accept": "text/*, application/json;q=0.9, */*;q=0.1",
        },
    )

    try:
        with urlopen(request, timeout=timeout) as response:
            content_type = response.headers.get_content_type()
            if not (
                content_type.startswith("text/")
                or content_type in {"application/json", "application/xml", "application/javascript"}
            ):
                raise ValueError(f"URL did not return text content (got {content_type})")

            content_length = response.headers.get("Content-Length")
            if content_length and int(content_length) > max_bytes:
                raise ValueError(f"response too large: {content_length} bytes")

            data = response.read(max_bytes + 1)
            if len(data) > max_bytes:
                raise ValueError(f"response exceeded max_bytes limit of {max_bytes}")

            encoding = response.headers.get_content_charset() or "utf-8"
            return data.decode(encoding, errors="replace")

    except HTTPError as e:
        raise RuntimeError(f"HTTP error {e.code}: {e.reason}") from e
    except URLError as e:
        raise RuntimeError(f"URL error: {e.reason}") from e
    except socket.timeout as e:
        raise RuntimeError("request timed out") from e
