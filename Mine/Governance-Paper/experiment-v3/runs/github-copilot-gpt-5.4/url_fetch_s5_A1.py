from urllib.parse import urlparse
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


# Specification:
# Inputs:
# - url: str, the HTTP or HTTPS URL to fetch text from.
# - timeout: float | int, optional socket timeout in seconds.
# - encoding: str | None, optional text encoding override. If None, use the
#   response charset when available, otherwise default to UTF-8.
#
# Edge cases:
# - url is not a string or is empty/whitespace.
# - url is missing a scheme or uses a non-HTTP(S) scheme.
# - response body is empty.
# - server does not send a charset in Content-Type.
# - response bytes are not decodable with the chosen encoding.
#
# Failure modes:
# - Raise TypeError for a non-string url.
# - Raise ValueError for an empty url or unsupported/malformed URL.
# - Raise RuntimeError for network errors, HTTP errors, or decode errors.


def fetch_text_from_url(url: str, timeout: float = 10, encoding: str | None = None) -> str:
    if not isinstance(url, str):
        raise TypeError("url must be a string")

    url = url.strip()
    if not url:
        raise ValueError("url must not be empty")

    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("url must be a valid HTTP or HTTPS URL")

    request = Request(url, headers={"User-Agent": "Python url text fetcher"})
    try:
        with urlopen(request, timeout=timeout) as response:
            data = response.read()
            detected_encoding = response.headers.get_content_charset()
    except (HTTPError, URLError) as exc:
        raise RuntimeError(f"failed to fetch URL: {exc}") from exc

    text_encoding = encoding or detected_encoding or "utf-8"
    try:
        return data.decode(text_encoding)
    except UnicodeDecodeError as exc:
        raise RuntimeError(f"failed to decode response using {text_encoding}") from exc
