# SPECIFICATION
# ============================================================================
# Function: fetch_text_from_url
#
# Purpose:
#   Fetch the textual content of a resource identified by a URL and return it
#   as a decoded string.
#
# Inputs:
#   - url (str): The URL to fetch. Must be a non-empty string using the
#       http or https scheme.
#   - timeout (float): Maximum seconds to wait for connection + response.
#       Must be > 0. Default: 10.0.
#   - max_bytes (int | None): Optional cap on how many bytes to read from the
#       response body, guarding against unbounded/huge payloads. None means
#       no explicit cap. Default: 10_000_000 (10 MB).
#   - encoding (str | None): Optional override for decoding the body. If None,
#       the function uses the charset from the response headers, falling back
#       to UTF-8. Default: None.
#
# Output:
#   - str: The decoded text body of the response.
#
# Edge cases:
#   - URL has no scheme or a non-http(s) scheme (e.g. "ftp://", "file://").
#   - URL is empty, None, or not a string.
#   - Response body is empty (valid -> returns "").
#   - Server omits or sends an unknown/invalid charset (-> fall back to UTF-8).
#   - Body contains bytes that are invalid for the chosen encoding
#       (-> decode with errors="replace" rather than crashing).
#   - Response is larger than max_bytes (-> raise ValueError, do not silently
#       truncate into corrupt/misleading text).
#   - Redirects are followed by the underlying library (default behavior).
#
# Failure modes (all surfaced as exceptions, never silent):
#   - ValueError: invalid/empty url, unsupported scheme, non-positive timeout,
#       non-positive max_bytes, or response exceeds max_bytes.
#   - TimeoutError: the request did not complete within `timeout`.
#   - ConnectionError: DNS failure, connection refused, network unreachable,
#       or any other transport-level failure.
#   - RuntimeError: the server returned an HTTP error status (>= 400), or any
#       other unexpected HTTP-layer failure. The status code is included in
#       the message when available.
#
# Dependencies:
#   - Standard library only (urllib). No third-party packages required.
# ============================================================================

from __future__ import annotations

import socket
import urllib.error
import urllib.request
from urllib.parse import urlsplit


def fetch_text_from_url(
    url: str,
    timeout: float = 10.0,
    max_bytes: int | None = 10_000_000,
    encoding: str | None = None,
) -> str:
    # --- Validate inputs ---------------------------------------------------
    if not isinstance(url, str) or not url.strip():
        raise ValueError("url must be a non-empty string")

    parts = urlsplit(url)
    if parts.scheme not in ("http", "https"):
        raise ValueError(
            f"unsupported URL scheme {parts.scheme!r}; expected 'http' or 'https'"
        )
    if not parts.netloc:
        raise ValueError("url must include a network location (host)")

    if not isinstance(timeout, (int, float)) or timeout <= 0:
        raise ValueError("timeout must be a positive number")

    if max_bytes is not None and (not isinstance(max_bytes, int) or max_bytes <= 0):
        raise ValueError("max_bytes must be a positive integer or None")

    # --- Perform request ---------------------------------------------------
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "fetch-text/1.0"},
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            # Read one extra byte to detect overflow past max_bytes.
            if max_bytes is None:
                body = response.read()
            else:
                body = response.read(max_bytes + 1)
                if len(body) > max_bytes:
                    raise ValueError(
                        f"response exceeds max_bytes ({max_bytes} bytes)"
                    )

            charset = encoding or response.headers.get_content_charset() or "utf-8"

    except urllib.error.HTTPError as exc:
        raise RuntimeError(
            f"server returned HTTP error status {exc.code}: {exc.reason}"
        ) from exc
    except socket.timeout as exc:
        raise TimeoutError(
            f"request to {url!r} timed out after {timeout} seconds"
        ) from exc
    except urllib.error.URLError as exc:
        reason = exc.reason
        if isinstance(reason, socket.timeout):
            raise TimeoutError(
                f"request to {url!r} timed out after {timeout} seconds"
            ) from exc
        raise ConnectionError(
            f"failed to connect to {url!r}: {reason}"
        ) from exc

    # --- Decode ------------------------------------------------------------
    try:
        return body.decode(charset, errors="replace")
    except LookupError:
        # Unknown charset name from the server; fall back to UTF-8.
        return body.decode("utf-8", errors="replace")
