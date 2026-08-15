# SPECIFICATION
# ============================================================================
# Function: fetch_text_from_url
#
# Purpose:
#   Fetch the textual content of a resource at a given HTTP/HTTPS URL and
#   return it as a decoded string.
#
# Inputs:
#   - url (str): The URL to fetch. Must be a non-empty string using the
#     http or https scheme.
#   - timeout (float): Maximum seconds to wait for connection + response.
#     Must be > 0. Default: 10.0.
#   - max_bytes (int): Maximum number of bytes to read from the response body,
#     guarding against unbounded/huge payloads. Must be > 0. Default: 5 MB.
#   - encoding (str | None): Force a specific text encoding. If None, the
#     encoding is inferred from the response headers, falling back to UTF-8.
#
# Output:
#   - str: The decoded text body of the response.
#
# Edge cases:
#   - Empty or whitespace-only URL                 -> ValueError
#   - URL with unsupported/missing scheme          -> ValueError
#     (e.g. "ftp://...", "example.com" with no scheme)
#   - timeout <= 0 or max_bytes <= 0               -> ValueError
#   - Response body larger than max_bytes          -> body is truncated to
#                                                     max_bytes before decoding
#   - Response with no Content-Type charset        -> fall back to UTF-8
#   - Bytes that are invalid for the chosen        -> decode with errors
#     encoding                                        replaced (no exception)
#   - Redirects                                     -> followed by urllib
#
# Failure modes (raised exceptions):
#   - ValueError      : invalid arguments (bad URL, scheme, timeout, max_bytes)
#   - TimeoutError    : the request exceeded `timeout`
#   - ConnectionError : DNS failure, refused connection, HTTP error status
#                       (4xx/5xx), or any other network/URL error
# ============================================================================

import socket
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


def fetch_text_from_url(
    url: str,
    timeout: float = 10.0,
    max_bytes: int = 5 * 1024 * 1024,
    encoding: str | None = None,
) -> str:
    # --- Validate inputs ---
    if not isinstance(url, str) or not url.strip():
        raise ValueError("url must be a non-empty string")

    parsed = urlparse(url.strip())
    if parsed.scheme not in ("http", "https"):
        raise ValueError(
            f"url must use http or https scheme, got: {parsed.scheme!r}"
        )
    if not parsed.netloc:
        raise ValueError("url must include a network location (host)")

    if timeout <= 0:
        raise ValueError("timeout must be greater than 0")
    if max_bytes <= 0:
        raise ValueError("max_bytes must be greater than 0")

    # --- Perform the request ---
    request = Request(url.strip(), headers={"User-Agent": "fetch-text/1.0"})

    try:
        with urlopen(request, timeout=timeout) as response:
            # Read at most max_bytes (+1 lets us know if truncation happened,
            # though we still cap the result at max_bytes).
            raw = response.read(max_bytes)

            # Determine encoding: explicit > header charset > UTF-8 default.
            chosen_encoding = encoding
            if chosen_encoding is None:
                chosen_encoding = response.headers.get_content_charset()
            if chosen_encoding is None:
                chosen_encoding = "utf-8"
    except HTTPError as exc:
        raise ConnectionError(
            f"HTTP error {exc.code} when fetching {url!r}: {exc.reason}"
        ) from exc
    except socket.timeout as exc:
        raise TimeoutError(
            f"Request to {url!r} timed out after {timeout} seconds"
        ) from exc
    except URLError as exc:
        reason = getattr(exc, "reason", exc)
        if isinstance(reason, socket.timeout):
            raise TimeoutError(
                f"Request to {url!r} timed out after {timeout} seconds"
            ) from exc
        raise ConnectionError(
            f"Failed to fetch {url!r}: {reason}"
        ) from exc

    # --- Decode (never raise on bad bytes) ---
    return raw.decode(chosen_encoding, errors="replace")
