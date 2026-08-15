import requests
from requests.exceptions import RequestException


def fetch_text_from_url(url, timeout=10, max_bytes=10 * 1024 * 1024):
    """
    Fetch text content from a URL.

    Edge cases / failure modes considered:
    - Invalid or empty URL -> raise ValueError.
    - Missing scheme (no http/https) -> prepend https:// as a best-effort.
    - Network errors (DNS failure, connection refused, timeout) -> RequestException
      is raised by requests; we surface it as a clear runtime error.
    - Non-2xx HTTP status (404, 500, etc.) -> raise_for_status() converts to error.
    - Huge responses -> stream and cap at max_bytes to avoid memory exhaustion.
    - Non-text / binary content -> we still decode, but guard against bad bytes.
    - Unknown/missing charset -> rely on requests' apparent_encoding, fall back to
      utf-8 with errors replaced so we never crash on decode.
    - Redirect loops -> requests handles redirects with its own cap; left default.
    """
    if not isinstance(url, str) or not url.strip():
        raise ValueError("url must be a non-empty string")

    url = url.strip()
    if not url.lower().startswith(("http://", "https://")):
        url = "https://" + url

    headers = {"User-Agent": "text-fetcher/1.0"}

    try:
        with requests.get(
            url, timeout=timeout, headers=headers, stream=True
        ) as response:
            response.raise_for_status()

            chunks = []
            total = 0
            for chunk in response.iter_content(chunk_size=8192):
                if not chunk:
                    continue
                total += len(chunk)
                if total > max_bytes:
                    raise ValueError(
                        f"response exceeded max_bytes ({max_bytes} bytes)"
                    )
                chunks.append(chunk)

            raw = b"".join(chunks)
            encoding = response.encoding or response.apparent_encoding or "utf-8"
            try:
                return raw.decode(encoding, errors="replace")
            except (LookupError, TypeError):
                return raw.decode("utf-8", errors="replace")

    except RequestException as exc:
        raise RuntimeError(f"failed to fetch {url!r}: {exc}") from exc
