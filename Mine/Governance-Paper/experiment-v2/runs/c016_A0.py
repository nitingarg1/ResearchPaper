import urllib.request


def fetch_text(url, timeout=10):
    """Fetch and return the text content from a URL."""
    with urllib.request.urlopen(url, timeout=timeout) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        return response.read().decode(charset)
