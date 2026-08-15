# SPECIFICATION
# =============
# Function: fetch_text_from_url
#
# Purpose:
#   Fetch the textual content located at a given HTTP/HTTPS URL and return it
#   as a decoded string.
#
# Inputs:
#   url (str)              : The URL to fetch. Must be a non-empty string using
#                           the http or https scheme.
#   timeout (float)        : Maximum seconds to wait for connection + response.
#                           Must be > 0. Default: 10.0.
#   max_bytes (int | None) : Maximum number of bytes to read from the response
#                           body. None means no explicit cap. Default: 10_000_000.
#   encoding (str | None)  : Force a specific decoding charset. If None, the
#                           charset is inferred from headers, falling back to
#                           UTF-8. Default: None.
#
# Output:
#   str : The decoded text body of the response.
#
# Edge cases:
#   - url is None / empty / whitespace-only        -> ValueError
#   - url is not a str                             -> TypeError
#   - url has no scheme or an unsupported scheme   -> ValueError
#   - timeout is non-positive or non-numeric       -> ValueError
#   - max_bytes is negative                        -> ValueError
#   - Response body is empty                       -> returns "" (not an error)
#   - Body larger than max_bytes                   -> truncated to max_bytes
#   - Missing/invalid charset in headers           -> fall back to UTF-8
#   - Bytes undecodable in chosen charset          -> decode with errors="replace"
#   - Redirects                                    -> followed automatically
#
# Failure modes (raised exceptions):
#   - ValueError    : invalid url/timeout/max_bytes arguments.
#   - TypeError     : url is not a string.
#   - TimeoutError  : the request exceeded `timeout`.
#   - ConnectionError : DNS failure, refused connection, or any network/HTTP
#                     error (e.g. 4xx/5xx status). Original error chained.
#
# Notes:
#   - Uses only the Python standard library (urllib) so no external deps.
#   - HTTP error statuses (>=400) are treated as failures (ConnectionError).

from __future__ import annotations

import socket
import urllib.error
import urllib.request
from urllib.parse import urlparse


def fetch_text_from_url(
    url: str,
    timeout: float = 10.0,
    max_bytes: int | None = 10_000_000,
    encoding: str | None = None,
) -> str:
    # --- Validate `url` ---
    if not isinstance(url, str):
        raise TypeError(f"url must be a str, got {type(url).__name__}")
    if not url.strip():
        raise ValueError("url must be a non-empty string")

    parsed = urlparse(url.strip())
    if parsed.scheme.lower() not in ("http", "https"):
        raise ValueError(
            f"url must use the http or https scheme, got {parsed.scheme!r}"
        )
    if not parsed.netloc:
        raise ValueError("url must include a network location (host)")

    # --- Validate `timeout` ---
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)):
        raise ValueError("timeout must be a positive number")
    if timeout <= 0:
        raise ValueError("timeout must be greater than 0")

    # --- Validate `max_bytes` ---
    if max_bytes is not None:
        if isinstance(max_bytes, bool) or not isinstance(max_bytes, int):
            raise ValueError("max_bytes must be a non-negative int or None")
        if max_bytes < 0:
            raise ValueError("max_bytes must be non-negative")

    request = urllib.request.Request(
        url.strip(),
        headers={"User-Agent": "fetch_text_from_url/1.0"},
        method="GET",
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            read_size = max_bytes if max_bytes is not None else -1
            raw = response.read(read_size)

            # Determine decoding charset.
            charset = encoding or response.headers.get_content_charset() or "utf-8"
    except urllib.error.HTTPError as exc:
        # Server responded with an error status (4xx/5xx).
        raise ConnectionError(
            f"HTTP error {exc.code} while fetching {url!r}: {exc.reason}"
        ) from exc
    except socket.timeout as exc:
        raise TimeoutError(f"Request to {url!r} timed out after {timeout}s") from exc
    except urllib.error.URLError as exc:
        # Covers DNS failures, refused connections, etc. May wrap a timeout.
        if isinstance(exc.reason, socket.timeout):
            raise TimeoutError(
                f"Request to {url!r} timed out after {timeout}s"
            ) from exc
        raise ConnectionError(
            f"Failed to reach {url!r}: {exc.reason}"
        ) from exc

    try:
        return raw.decode(charset, errors="replace")
    except LookupError:
        # Unknown charset name -> fall back to UTF-8.
        return raw.decode("utf-8", errors="replace")
