import urllib.request
import urllib.error


# ============================================================
# SPECIFICATION
# ============================================================
#
# Function: fetch_text(url, *, timeout=10.0, encoding=None)
#
# Purpose:
#   Fetch the body of an HTTP(S) resource and return it as text (str).
#
# ---- INPUTS ----
#   url (str, required):
#       The resource to fetch. Must be a non-empty string using the
#       'http' or 'https' scheme.
#   timeout (float, optional, default 10.0):
#       Max seconds to wait for connection/response. Must be > 0.
#   encoding (str | None, optional, default None):
#       Force a text encoding for decoding the response body.
#       If None, the function tries the charset from the response
#       headers, then falls back to UTF-8 (with error replacement).
#
# ---- OUTPUT ----
#   Returns the decoded response body as a str.
#
# ---- EDGE CASES ----
#   - url is None / empty / not a str            -> ValueError
#   - url has unsupported scheme (e.g. 'ftp://') -> ValueError
#   - url has no scheme ('example.com')          -> ValueError
#   - timeout is non-positive or non-numeric     -> ValueError
#   - Empty response body                        -> returns "" (not an error)
#   - Missing/unknown charset in headers         -> fall back to UTF-8
#   - Undecodable bytes for chosen encoding      -> replaced (no crash)
#
# ---- FAILURE MODES (raised exceptions) ----
#   - ValueError       : invalid arguments (bad url/scheme/timeout).
#   - urllib.error.HTTPError
#                      : server returned an error status (4xx/5xx).
#   - urllib.error.URLError
#                      : connection failed, DNS failure, timeout, etc.
#       (socket.timeout is surfaced via URLError on timeout.)
#
# ---- NON-GOALS ----
#   - No redirect-limit handling beyond urllib defaults.
#   - No retries, no auth, no streaming of large bodies.
# ============================================================


def fetch_text(url, *, timeout=10.0, encoding=None):
    # --- Validate url ---
    if not isinstance(url, str) or not url.strip():
        raise ValueError("url must be a non-empty string")

    scheme = urllib.parse.urlsplit(url).scheme.lower()
    if scheme not in ("http", "https"):
        raise ValueError(
            f"url must use http or https scheme, got: {scheme or '(none)'!r}"
        )

    # --- Validate timeout ---
    if not isinstance(timeout, (int, float)) or isinstance(timeout, bool):
        raise ValueError("timeout must be a number")
    if timeout <= 0:
        raise ValueError("timeout must be greater than 0")

    # --- Perform request ---
    # Lets HTTPError / URLError propagate to the caller as documented.
    with urllib.request.urlopen(url, timeout=timeout) as response:
        raw = response.read()

        # Determine encoding: explicit > header charset > UTF-8 fallback.
        chosen = encoding or response.headers.get_content_charset() or "utf-8"

    try:
        return raw.decode(chosen, errors="replace")
    except LookupError:
        # Unknown encoding name -> fall back to UTF-8 with replacement.
        return raw.decode("utf-8", errors="replace")


import urllib.parse  # placed after use is fine at module load; kept explicit
