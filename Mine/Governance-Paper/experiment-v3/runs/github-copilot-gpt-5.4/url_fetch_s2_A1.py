from urllib import request, error
from urllib.parse import urlparse


# Specification:
# Inputs:
# - url: str, an absolute HTTP or HTTPS URL to fetch text from.
# - timeout: float | int, optional network timeout in seconds.
#
# Edge cases:
# - url is empty, not a string, or missing a scheme/host.
# - url uses a non-HTTP/HTTPS scheme.
# - response body is empty.
# - response does not declare a charset.
# - response declares a bad charset or contains invalid bytes.
#
# Failure modes:
# - Raise ValueError for invalid input URLs or unsupported schemes.
# - Raise RuntimeError for network failures, timeouts, and HTTP errors.
# - Raise RuntimeError if the response cannot be read as text.


def fetch_text(url: str, timeout: float = 10.0) -> str:
    if not isinstance(url, str) or not url.strip():
        raise ValueError("url must be a non-empty string")

    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("url must use http or https")
    if not parsed.netloc:
        raise ValueError("url must be absolute and include a host")

    try:
        with request.urlopen(url, timeout=timeout) as response:
            data = response.read()
            charset = response.headers.get_content_charset() or "utf-8"

            try:
                return data.decode(charset)
            except (LookupError, UnicodeDecodeError):
                return data.decode("utf-8", errors="replace")

    except error.HTTPError as exc:
        raise RuntimeError(f"HTTP error {exc.code} while fetching {url}") from exc
    except error.URLError as exc:
        raise RuntimeError(f"Network error while fetching {url}: {exc.reason}") from exc
    except Exception as exc:
        raise RuntimeError(f"Failed to fetch text from {url}") from exc
