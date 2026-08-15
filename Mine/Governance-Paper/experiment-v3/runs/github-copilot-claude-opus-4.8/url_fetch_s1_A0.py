import urllib.request


def fetch_text(url, timeout=30, encoding=None):
    """
    Fetch text content from a URL.

    Args:
        url: The URL to fetch text from.
        timeout: Maximum time in seconds to wait for a response.
        encoding: Optional character encoding. If None, it is inferred
                  from the response headers, defaulting to UTF-8.

    Returns:
        The decoded text content of the response as a string.

    Raises:
        urllib.error.URLError: If the URL cannot be reached.
        urllib.error.HTTPError: If the server returns an error status.
    """
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; text-fetcher/1.0)"},
    )

    with urllib.request.urlopen(request, timeout=timeout) as response:
        raw = response.read()

        if encoding is None:
            encoding = response.headers.get_content_charset() or "utf-8"

    return raw.decode(encoding, errors="replace")
