# SPECIFICATION
# =============
# Function: fetch_text_from_url
#
# Purpose:
#   Fetch the textual content from an HTTP/HTTPS URL and return it as a string.
#
# Inputs:
#   - url (str): The URL to fetch. Must be a non-empty string using the
#       http or https scheme.
#   - timeout (float): Maximum seconds to wait for connection/response.
#       Must be > 0. Defaults to 10.0.
#   - max_bytes (int | None): Optional cap on the number of bytes read from
#       the response body to guard against unbounded/huge payloads.
#       None means no limit. Defaults to 5_000_000 (5 MB).
#   - encoding (str | None): Optional override for decoding the body. If None,
#       the encoding is taken from the response headers, falling back to UTF-8.
#
# Output:
#   - (str): The decoded text body of the response.
#
# Edge cases:
#   - url is None, not a str, empty, or whitespace-only -> ValueError.
#   - url has an unsupported scheme (e.g. ftp://, file://) -> ValueError.
#   - timeout <= 0 -> ValueError.
#   - max_bytes is provided but <= 0 -> ValueError.
#   - Response body is empty -> returns "" (not an error).
#   - Response larger than max_bytes -> body is truncated at max_bytes.
#   - Body bytes are not valid in the chosen encoding -> decoded with
#       errors="replace" so the function still returns a string.
#   - Redirects -> followed by the underlying urllib opener.
#
# Failure modes (all surfaced as RuntimeError with a descriptive message,
# chained from the original exception):
#   - DNS resolution / connection refused / network unreachable.
#   - Timeout exceeded.
#   - Non-2xx HTTP status (e.g. 404, 500) via HTTPError.
#   - Malformed URL that urllib rejects.
#
# Dependencies:
#   - Standard library only (urllib), so no third-party packages required.

from __future__ import annotations

import urllib.error
import urllib.request
from urllib.parse import urlparse


def fetch_text_from_url(
    url: str,
    timeout: float = 10.0,
    max_bytes: int | None = 5_000_000,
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

    if max_bytes is not None and max_bytes <= 0:
        raise ValueError("max_bytes must be greater than 0 or None")

    request = urllib.request.Request(
        url.strip(),
        headers={"User-Agent": "fetch-text-from-url/1.0"},
    )

    # --- Perform request and read body ---
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            if max_bytes is None:
                body = response.read()
            else:
                body = response.read(max_bytes)

            resp_encoding = encoding or response.headers.get_content_charset()
    except urllib.error.HTTPError as exc:
        raise RuntimeError(
            f"HTTP error {exc.code} while fetching {url!r}: {exc.reason}"
        ) from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(
            f"Failed to reach {url!r}: {exc.reason}"
        ) from exc
    except (TimeoutError, OSError) as exc:
        raise RuntimeError(f"Error fetching {url!r}: {exc}") from exc

    # --- Decode body to text ---
    return body.decode(resp_encoding or "utf-8", errors="replace")
