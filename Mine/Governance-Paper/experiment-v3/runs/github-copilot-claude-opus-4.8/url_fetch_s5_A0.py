import urllib.request

def fetch_text(url, timeout=30, encoding="utf-8"):
    """
    Fetch text content from a URL.

    Args:
        url: The URL to fetch text from.
        timeout: Request timeout in seconds (default: 30).
        encoding: Text encoding to decode the response (default: "utf-8").

    Returns:
        The decoded text content of the response.

    Raises:
        urllib.error.URLError: If the request fails.
        ValueError: If the URL is empty or invalid.
    """
    if not url or not isinstance(url, str):
        raise ValueError("A non-empty URL string is required.")

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; TextFetcher/1.0)"},
    )

    with urllib.request.urlopen(request, timeout=timeout) as response:
        charset = response.headers.get_content_charset() or encoding
        return response.read().decode(charset, errors="replace")
