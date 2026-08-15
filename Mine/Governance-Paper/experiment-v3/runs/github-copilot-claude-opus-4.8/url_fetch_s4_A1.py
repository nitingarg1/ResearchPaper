# SPECIFICATION
# ============================================================================
# Function: fetch_text_from_url
#
# Purpose:
#   Fetch and return the textual content located at a given HTTP/HTTPS URL.
#
# Inputs:
#   - url (str): The URL to fetch. Must be a non-empty string using the
#       http:// or https:// scheme.
#   - timeout (float): Maximum seconds to wait for connection + response.
#       Must be a positive number. Defaults to 10.0.
#   - encoding (str | None): Optional explicit character encoding used to
#       decode the response body. If None, the encoding is inferred from the
#       response headers, falling back to UTF-8. Defaults to None.
#   - max_bytes (int | None): Optional cap on how many bytes to read from the
#       response body, guarding against unbounded/huge payloads. If None, the
#       full body is read. Defaults to None.
#
# Output:
#   - str: The decoded text content of the response body.
#
# Edge cases:
#   - Empty or whitespace-only url            -> ValueError.
#   - url with unsupported scheme (ftp, file) -> ValueError.
#   - url missing a scheme entirely           -> ValueError.
#   - Non-positive timeout                    -> ValueError.
#   - Negative max_bytes                       -> ValueError.
#   - Response body is empty                   -> returns "" (not an error).
#   - Body larger than max_bytes              -> truncated to max_bytes.
#   - Bytes that fail strict decoding          -> decoded with errors="replace"
#                                                 so the call still returns text.
#   - Redirects                                -> followed automatically by urllib.
#
# Failure modes (raised as exceptions, never silently swallowed):
#   - Invalid argument values                  -> ValueError.
#   - DNS failure / connection refused / reset -> ConnectionError.
#   - Timeout exceeded                         -> TimeoutError.
#   - HTTP error status (4xx, 5xx)             -> RuntimeError (with status code).
#   - Any other URL/transport error            -> RuntimeError.
# ============================================================================

from __future__ import annotations

import socket
import urllib.error
import urllib.request
from urllib.parse import urlparse

_ALLOWED_SCHEMES = ("http", "https")


def fetch_text_from_url(
    url: str,
    timeout: float = 10.0,
    encoding: str | None = None,
    max_bytes: int | None = None,
) -> str:
    # --- Validate inputs ---------------------------------------------------
    if not isinstance(url, str) or not url.strip():
        raise ValueError("url must be a non-empty string")

    parsed = urlparse(url.strip())
    if not parsed.scheme:
        raise ValueError(f"url is missing a scheme: {url!r}")
    if parsed.scheme.lower() not in _ALLOWED_SCHEMES:
        raise ValueError(
            f"unsupported url scheme {parsed.scheme!r}; "
            f"expected one of {_ALLOWED_SCHEMES}"
        )
    if not parsed.netloc:
        raise ValueError(f"url is missing a host: {url!r}")

    if not isinstance(timeout, (int, float)) or timeout <= 0:
        raise ValueError("timeout must be a positive number")

    if max_bytes is not None and (not isinstance(max_bytes, int) or max_bytes < 0):
        raise ValueError("max_bytes must be a non-negative integer or None")

    # --- Perform the request ----------------------------------------------
    request = urllib.request.Request(
        url.strip(),
        headers={"User-Agent": "fetch-text-from-url/1.0"},
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read() if max_bytes is None else response.read(max_bytes)
            resolved_encoding = (
                encoding
                or response.headers.get_content_charset()
                or "utf-8"
            )
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"HTTP error {exc.code} for {url!r}: {exc.reason}") from exc
    except socket.timeout as exc:
        raise TimeoutError(f"request to {url!r} timed out after {timeout}s") from exc
    except urllib.error.URLError as exc:
        reason = getattr(exc, "reason", exc)
        if isinstance(reason, socket.timeout):
            raise TimeoutError(f"request to {url!r} timed out after {timeout}s") from exc
        if isinstance(reason, (socket.gaierror, ConnectionError, OSError)):
            raise ConnectionError(f"failed to connect to {url!r}: {reason}") from exc
        raise RuntimeError(f"failed to fetch {url!r}: {reason}") from exc

    # --- Decode body -------------------------------------------------------
    try:
        return raw.decode(resolved_encoding)
    except (LookupError, UnicodeDecodeError):
        # Unknown encoding name or undecodable bytes: never lose the payload.
        return raw.decode("utf-8", errors="replace")
