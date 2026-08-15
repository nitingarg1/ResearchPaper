from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


# Specification:
# Inputs:
# - url: string URL to fetch text from.
# - timeout: optional number of seconds to wait before giving up.
# - encoding: optional text encoding override; if omitted, use the server's declared charset,
#   or UTF-8 as a fallback.
#
# Edge cases:
# - Empty or non-string url: reject with ValueError.
# - Response without a charset: decode as UTF-8.
# - Non-2xx HTTP response: raise RuntimeError.
# - Invalid or unreachable URL: raise RuntimeError.
# - Response bytes that cannot be decoded with the chosen encoding: raise RuntimeError.
#
# Failure modes:
# - Network/DNS/connection/timeout failures.
# - HTTP failures such as 404 or 500.
# - Text decoding failures.
def fetch_text_from_url(url: str, timeout: float = 10.0, encoding: str | None = None) -> str:
    if not isinstance(url, str) or not url.strip():
        raise ValueError("url must be a non-empty string")

    request = Request(url, headers={"User-Agent": "Python urllib text fetcher"})

    try:
        with urlopen(request, timeout=timeout) as response:
            charset = encoding or response.headers.get_content_charset() or "utf-8"
            data = response.read()
            try:
                return data.decode(charset)
            except UnicodeDecodeError as exc:
                raise RuntimeError(f"failed to decode response using {charset}") from exc
    except HTTPError as exc:
        raise RuntimeError(f"HTTP error {exc.code} while fetching {url}") from exc
    except URLError as exc:
        raise RuntimeError(f"failed to fetch {url}: {exc.reason}") from exc
