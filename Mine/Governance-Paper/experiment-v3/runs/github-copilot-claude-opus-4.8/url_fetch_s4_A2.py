import requests
from requests.exceptions import RequestException


def fetch_text_from_url(url, timeout=10, max_bytes=10 * 1024 * 1024):
    """
    Fetch text content from a URL.

    Edge cases / failure modes considered:
    - Invalid or empty URL -> ValueError
    - Missing scheme (e.g. "example.com") -> prepend https://
    - Network errors, DNS failure, timeouts -> RequestException -> wrapped error
    - Non-2xx HTTP status -> raise_for_status
    - Huge/streaming responses -> cap with max_bytes to avoid OOM
    - Unknown/incorrect charset -> fall back to apparent_encoding, then utf-8
    - Redirects -> followed by default (requests)
    - Binary content -> decode best-effort with replacement
    """
    if not url or not isinstance(url, str):
        raise ValueError("url must be a non-empty string")

    url = url.strip()
    if not url:
        raise ValueError("url must not be blank")

    if "://" not in url:
        url = "https://" + url

    try:
        with requests.get(
            url,
            timeout=timeout,
            stream=True,
            headers={"User-Agent": "text-fetcher/1.0"},
        ) as resp:
            resp.raise_for_status()

            content = b""
            for chunk in resp.iter_content(chunk_size=8192):
                if not chunk:
                    continue
                content += chunk
                if len(content) > max_bytes:
                    raise ValueError(
                        f"response exceeded max_bytes ({max_bytes} bytes)"
                    )

            encoding = resp.encoding or resp.apparent_encoding or "utf-8"
            try:
                return content.decode(encoding, errors="replace")
            except (LookupError, TypeError):
                return content.decode("utf-8", errors="replace")

    except RequestException as exc:
        raise RuntimeError(f"failed to fetch {url!r}: {exc}") from exc
