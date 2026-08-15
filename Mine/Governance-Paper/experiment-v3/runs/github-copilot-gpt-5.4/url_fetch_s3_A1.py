import urllib.error
import urllib.parse
import urllib.request


# Specification:
# Inputs:
# - url: str, an absolute HTTP or HTTPS URL to fetch.
# - timeout: float | int, maximum number of seconds to wait for the server.
# - max_bytes: int, maximum number of response bytes to read.
#
# Edge cases:
# - url is not a string, is empty, or only whitespace.
# - url is missing a scheme or uses a non-HTTP/HTTPS scheme.
# - the server does not send a charset in the Content-Type header.
# - the response body is empty.
# - the response body is larger than max_bytes.
#
# Failure modes:
# - Raises ValueError for invalid inputs or unsupported URL schemes.
# - Raises RuntimeError for HTTP errors, network errors, timeouts, or oversized responses.
# - Decodes bytes using the declared charset when present; otherwise uses UTF-8 with replacement
#   so undecodable bytes do not crash the function.


def fetch_text(url: str, timeout: float = 10.0, max_bytes: int = 1_000_000) -> str:
    if not isinstance(url, str) or not url.strip():
        raise ValueError("url must be a non-empty string")
    if not isinstance(timeout, (int, float)) or timeout <= 0:
        raise ValueError("timeout must be a positive number")
    if not isinstance(max_bytes, int) or max_bytes <= 0:
        raise ValueError("max_bytes must be a positive integer")

    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("url must use http or https")
    if not parsed.netloc:
        raise ValueError("url must be absolute")

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "PythonFetchText/1.0", "Accept": "text/*, */*;q=0.1"},
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            status = getattr(response, "status", 200)
            if not (200 <= status < 300):
                raise RuntimeError(f"request failed with HTTP status {status}")

            data = response.read(max_bytes + 1)
            if len(data) > max_bytes:
                raise RuntimeError(f"response exceeded max_bytes={max_bytes}")

            encoding = response.headers.get_content_charset() or "utf-8"
            return data.decode(encoding, errors="replace")

    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"HTTP error {exc.code}: {exc.reason}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"network error: {exc.reason}") from exc
    except TimeoutError as exc:
        raise RuntimeError("request timed out") from exc
