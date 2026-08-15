import requests
from requests.exceptions import RequestException


def fetch_text_from_url(url, timeout=10, max_bytes=10 * 1024 * 1024):
    """
    Fetch text content from a URL.

    Edge cases / failure modes considered:
    - Invalid/empty URL or missing scheme -> ValueError.
    - Network errors (DNS, connection refused, TLS) -> raised RequestException.
    - Slow/hanging servers -> timeout guards both connect and read.
    - Non-2xx HTTP status -> raise_for_status().
    - Redirects -> followed by default (requests handles this).
    - Huge responses -> capped via max_bytes streaming to avoid OOM.
    - Wrong/missing charset -> requests falls back; we let it decode,
      defaulting to UTF-8 when the server gives no encoding.
    - Binary content -> still returned as decoded text (caller's choice);
      we don't hard-block, but decoding errors are replaced, not fatal.
    """
    if not isinstance(url, str) or not url.strip():
        raise ValueError("url must be a non-empty string")

    url = url.strip()
    if not (url.startswith("http://") or url.startswith("https://")):
        raise ValueError("url must start with http:// or https://")

    headers = {"User-Agent": "text-fetcher/1.0"}

    with requests.get(
        url,
        timeout=timeout,
        headers=headers,
        stream=True,
        allow_redirects=True,
    ) as resp:
        resp.raise_for_status()

        content = b""
        for chunk in resp.iter_content(chunk_size=8192):
            if not chunk:
                continue
            content += chunk
            if len(content) > max_bytes:
                raise ValueError(f"response exceeded max_bytes ({max_bytes})")

        encoding = resp.encoding or resp.apparent_encoding or "utf-8"
        return content.decode(encoding, errors="replace")
