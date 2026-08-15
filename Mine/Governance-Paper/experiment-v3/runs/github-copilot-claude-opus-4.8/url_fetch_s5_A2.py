import requests
from requests.exceptions import RequestException


def fetch_text_from_url(url, timeout=10, max_bytes=10 * 1024 * 1024):
    """
    Fetch and return text content from a URL.

    Args:
        url: The URL to fetch.
        timeout: Seconds to wait for connect/read before giving up.
        max_bytes: Maximum number of bytes to read (guards against huge responses).

    Returns:
        The decoded text content of the response.

    Raises:
        ValueError: If the URL is empty/invalid or the response is too large.
        RuntimeError: If the request fails or returns a non-success status.
    """
    if not isinstance(url, str) or not url.strip():
        raise ValueError("URL must be a non-empty string.")

    url = url.strip()
    if not (url.startswith("http://") or url.startswith("https://")):
        raise ValueError("URL must start with 'http://' or 'https://'.")

    try:
        with requests.get(
            url,
            timeout=timeout,
            stream=True,
            headers={"User-Agent": "text-fetcher/1.0"},
        ) as response:
            response.raise_for_status()

            content = bytearray()
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    content.extend(chunk)
                    if len(content) > max_bytes:
                        raise ValueError(
                            f"Response exceeded max_bytes ({max_bytes} bytes)."
                        )

            encoding = response.encoding or response.apparent_encoding or "utf-8"
            return bytes(content).decode(encoding, errors="replace")

    except RequestException as exc:
        raise RuntimeError(f"Failed to fetch URL {url!r}: {exc}") from exc
