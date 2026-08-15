import urllib.request


def fetch_text(url, timeout=30, encoding="utf-8"):
    """Fetch text content from a URL.

    Args:
        url: The URL to fetch text from.
        timeout: Maximum time in seconds to wait for a response.
        encoding: Character encoding used to decode the response body.

    Returns:
        The response body decoded as a string.

    Raises:
        urllib.error.URLError: If the request fails (network/HTTP errors).
        ValueError: If the URL scheme is not http or https.
    """
    if not url.lower().startswith(("http://", "https://")):
        raise ValueError("URL must use http or https scheme")

    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        charset = response.headers.get_content_charset() or encoding
        return response.read().decode(charset, errors="replace")
