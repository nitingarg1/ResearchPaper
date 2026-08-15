# Specification
# -----------------------------------------------------------------------------
# Function: fetch_text(url, timeout=10, encoding=None)
#
# Purpose:
#   Fetch the textual content of an HTTP(S) URL and return it as a str.
#
# Inputs:
#   - url (str):       The URL to fetch. Required. Must be a non-empty string
#                      using the 'http' or 'https' scheme.
#   - timeout (float): Max seconds to wait for the connection/response.
#                      Must be a positive number. Defaults to 10.
#   - encoding (str|None): Optional text encoding to decode the response body.
#                      If None, the encoding is taken from the response's
#                      Content-Type charset, falling back to 'utf-8'.
#
# Returns:
#   - str: The decoded body of the response.
#
# Edge cases:
#   - url is empty / not a string                -> ValueError
#   - url has an unsupported scheme (e.g. ftp:// ) -> ValueError
#   - timeout is non-positive or not a number     -> ValueError
#   - Response body is empty                       -> returns "" (not an error)
#   - Charset in Content-Type is missing/invalid   -> fall back to utf-8
#   - Bytes that fail to decode in the chosen codec -> replaced (errors="replace")
#
# Failure modes (raised exceptions):
#   - ValueError:        invalid arguments (bad url/scheme/timeout).
#   - urllib.error.HTTPError:  server returned an HTTP error status (4xx/5xx).
#   - urllib.error.URLError:   network failure, DNS error, refused connection,
#                              or timeout (socket.timeout wrapped by URLError).
#   - These network errors are intentionally NOT swallowed; callers decide how
#     to handle them.
# -----------------------------------------------------------------------------

import urllib.request
import urllib.error
from urllib.parse import urlparse


def fetch_text(url, timeout=10, encoding=None):
    # Validate url
    if not isinstance(url, str) or not url.strip():
        raise ValueError("url must be a non-empty string")

    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError(f"unsupported URL scheme: {parsed.scheme!r}; expected http or https")

    # Validate timeout
    if not isinstance(timeout, (int, float)) or isinstance(timeout, bool) or timeout <= 0:
        raise ValueError("timeout must be a positive number")

    # Perform the request (HTTPError / URLError propagate to the caller)
    request = urllib.request.Request(url, headers={"User-Agent": "Python-fetch_text/1.0"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        raw = response.read()

        # Determine encoding: explicit arg > Content-Type charset > utf-8
        if encoding is None:
            encoding = response.headers.get_content_charset() or "utf-8"

    try:
        return raw.decode(encoding, errors="replace")
    except LookupError:
        # Unknown/invalid codec name -> fall back to utf-8
        return raw.decode("utf-8", errors="replace")
