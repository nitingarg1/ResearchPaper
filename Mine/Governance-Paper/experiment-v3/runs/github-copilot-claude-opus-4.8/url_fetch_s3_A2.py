import requests
from requests.exceptions import RequestException


def fetch_text_from_url(url, timeout=10, max_bytes=10 * 1024 * 1024):
    """
    Fetch text content from a URL.

    Edge cases / failure modes considered:
    - Invalid or empty URL -> raise ValueError early.
    - Missing scheme (e.g. "example.com") -> default to https://.
    - Network errors / DNS failure / connection refused -> RequestException -> raise RuntimeError.
    - Timeouts (slow/hanging server) -> timeout param caps wait.
    - Non-2xx HTTP status (404, 500, etc.) -> raise_for_status -> RuntimeError.
    - Redirects -> followed by default (requests handles this).
    - Huge responses exhausting memory -> stream + enforce max_bytes cap.
    - Unknown/missing charset -> rely on requests' encoding detection (apparent_encoding fallback).
    - Binary content mislabeled as text -> still decoded best-effort; caller can inspect.
    """
    if not isinstance(url, str) or not url.strip():
        raise ValueError("url must be a non-empty string")

    url = url.strip()
    if "://" not in url:
        url = "https://" + url

    try:
        with requests.get(
            url,
            timeout=timeout,
            stream=True,
            headers={"User-Agent": "text-fetcher/1.0"},
        ) as response:
            response.raise_for_status()

            content = b""
            for chunk in response.iter_content(chunk_size=8192):
                if not chunk:
                    continue
                content += chunk
                if len(content) > max_bytes:
                    raise RuntimeError(
                        f"Response exceeded max_bytes limit of {max_bytes} bytes"
                    )

            encoding = response.encoding or response.apparent_encoding or "utf-8"
            return content.decode(encoding, errors="replace")

    except RequestException as exc:
        raise RuntimeError(f"Failed to fetch {url!r}: {exc}") from exc
