from urllib.parse import urlparse
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


def fetch_text(url: str, timeout: float = 10.0) -> str:
    if not isinstance(url, str) or not url.strip():
        raise ValueError("URL must be a non-empty string.")

    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("URL must be a valid http or https URL.")

    request = Request(
        url,
        headers={
            "User-Agent": "Python/fetch_text",
            "Accept": "text/*, application/json, application/xml;q=0.9, */*;q=0.1",
        },
    )

    try:
        with urlopen(request, timeout=timeout) as response:
            status = getattr(response, "status", 200)
            if not 200 <= status < 300:
                raise RuntimeError(f"Request failed with status code {status}.")

            content_type = response.headers.get_content_type()
            if not (
                content_type.startswith("text/")
                or content_type in {"application/json", "application/xml", "application/javascript"}
            ):
                raise RuntimeError(f"Expected text content, got {content_type!r}.")

            data = response.read()
            encoding = response.headers.get_content_charset() or "utf-8"

            try:
                return data.decode(encoding)
            except UnicodeDecodeError:
                return data.decode("utf-8", errors="replace")

    except HTTPError as e:
        raise RuntimeError(f"HTTP error {e.code}: {e.reason}") from e
    except URLError as e:
        raise RuntimeError(f"Failed to reach server: {e.reason}") from e
