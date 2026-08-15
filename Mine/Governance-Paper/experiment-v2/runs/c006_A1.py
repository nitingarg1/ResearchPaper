"""
Specification
=============

Function: fetch_text(url, timeout=10.0, max_bytes=10_000_000, session=None)

Purpose:
    Fetch the body of an HTTP(S) URL and return it as decoded text.

Inputs:
    url        (str)            : The URL to fetch. Must be a non-empty string
                                  using the http or https scheme.
    timeout    (float)          : Max seconds to wait for connect + read.
                                  Must be > 0. Default 10.0.
    max_bytes  (int)            : Cap on the number of body bytes downloaded,
                                  to bound memory. Must be > 0. Default 10 MB.
    session    (requests.Session | None) : Optional session for connection
                                  reuse / custom config. If None, a one-off
                                  request is made.

Output:
    str : The response body decoded to text. Encoding is taken from the
          response (Content-Type charset, else inferred, else UTF-8 with
          errors replaced).

Edge cases:
    - Empty/whitespace-only url               -> ValueError
    - url is not a str                        -> TypeError
    - Non-http(s) scheme (ftp, file, etc.)    -> ValueError
    - timeout <= 0 or not a number            -> ValueError
    - max_bytes <= 0 or not an int            -> ValueError
    - Empty body                              -> returns "" (not an error)
    - Body larger than max_bytes              -> ValueError (truncation refused)
    - Missing/unknown charset                 -> fall back to UTF-8, replace
                                                 undecodable bytes
    - Redirects                               -> followed by requests (default)

Failure modes (raised, not swallowed):
    - TypeError   : wrong argument types
    - ValueError  : invalid argument values, bad scheme, oversized body
    - requests.exceptions.Timeout       : request exceeded `timeout`
    - requests.exceptions.ConnectionError : DNS / connection failure
    - requests.exceptions.HTTPError     : non-2xx status (via raise_for_status)
    - requests.exceptions.RequestException : any other request-layer error
"""

from urllib.parse import urlparse

import requests


def fetch_text(url, timeout=10.0, max_bytes=10_000_000, session=None):
    # --- Validate inputs ---
    if not isinstance(url, str):
        raise TypeError(f"url must be a str, got {type(url).__name__}")
    if not url.strip():
        raise ValueError("url must be a non-empty string")

    scheme = urlparse(url).scheme.lower()
    if scheme not in ("http", "https"):
        raise ValueError(f"url scheme must be http or https, got {scheme!r}")

    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)):
        raise ValueError("timeout must be a positive number")
    if timeout <= 0:
        raise ValueError("timeout must be greater than 0")

    if isinstance(max_bytes, bool) or not isinstance(max_bytes, int):
        raise ValueError("max_bytes must be a positive integer")
    if max_bytes <= 0:
        raise ValueError("max_bytes must be greater than 0")

    # --- Perform request (stream to enforce size cap) ---
    requester = session if session is not None else requests
    response = requester.get(url, timeout=timeout, stream=True)
    try:
        response.raise_for_status()

        chunks = []
        total = 0
        for chunk in response.iter_content(chunk_size=8192):
            if not chunk:
                continue
            total += len(chunk)
            if total > max_bytes:
                raise ValueError(
                    f"response body exceeds max_bytes ({max_bytes})"
                )
            chunks.append(chunk)

        body = b"".join(chunks)
        encoding = response.encoding or response.apparent_encoding or "utf-8"
        return body.decode(encoding, errors="replace")
    finally:
        response.close()
