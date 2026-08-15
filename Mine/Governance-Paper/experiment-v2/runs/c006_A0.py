import urllib.request


def fetch_text(url, timeout=30, encoding=None):
    """Fetch text content from a URL.

    Args:
        url: The URL to fetch.
        timeout: Request timeout in seconds.
        encoding: Optional character encoding. If None, derived from the
            response headers, falling back to UTF-8.

    Returns:
        The response body decoded as text.
    """
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        raw = response.read()
        if encoding is None:
            encoding = response.headers.get_content_charset() or "utf-8"
    return raw.decode(encoding, errors="replace")
