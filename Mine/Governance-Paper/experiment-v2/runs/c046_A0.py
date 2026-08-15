import urllib.request


def fetch_text(url, timeout=30):
    """Fetch text content from a URL.

    Args:
        url: The URL to fetch text from.
        timeout: Request timeout in seconds (default: 30).

    Returns:
        The decoded text content of the response.

    Raises:
        urllib.error.URLError: If the request fails.
        urllib.error.HTTPError: If the server returns an error status.
    """
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        return response.read().decode(charset)
