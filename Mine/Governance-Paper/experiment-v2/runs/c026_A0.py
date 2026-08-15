import urllib.request


def fetch_text(url, timeout=30, encoding=None):
    """Fetch text content from a URL.

    Args:
        url: The URL to fetch.
        timeout: Request timeout in seconds.
        encoding: Optional character encoding. If None, attempts to detect
            from the response headers, falling back to UTF-8.

    Returns:
        The decoded text content of the response.

    Raises:
        urllib.error.URLError: If the request fails.
        ValueError: If the URL scheme is not http or https.
    """
    if not url.lower().startswith(("http://", "https://")):
        raise ValueError("URL must use http or https scheme")

    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        raw = response.read()
        if encoding is None:
            encoding = response.headers.get_content_charset() or "utf-8"
        return raw.decode(encoding, errors="replace")
