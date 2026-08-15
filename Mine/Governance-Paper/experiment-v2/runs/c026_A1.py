import urllib.request
import urllib.error


def fetch_text(url, timeout=10, encoding=None):
    """
    Fetch text content from a URL.

    Specification
    -------------
    Inputs:
        url (str)      : The HTTP/HTTPS URL to fetch. Required.
        timeout (float): Max seconds to wait for the response. Default 10.
        encoding (str) : Character encoding to decode the body. If None,
                         derive it from the response headers, falling back
                         to UTF-8.

    Returns:
        str: The decoded text body of the response.

    Edge cases:
        - URL is empty / None / not a str            -> ValueError.
        - URL has no scheme or an unsupported scheme
          (only http/https allowed)                  -> ValueError.
        - Response declares no charset                -> default to UTF-8.
        - Body contains bytes invalid for the chosen
          encoding                                    -> decode with
                                                          errors="replace".

    Failure modes (raised as exceptions):
        - Non-2xx HTTP status (e.g. 404, 500)        -> urllib.error.HTTPError.
        - DNS failure, connection refused, timeout,
          and other network errors                   -> urllib.error.URLError.
        - Invalid argument types/values              -> ValueError.
    """
    if not isinstance(url, str) or not url.strip():
        raise ValueError("url must be a non-empty string")

    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("url must use http or https scheme")

    request = urllib.request.Request(url, headers={"User-Agent": "fetch-text/1.0"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        raw = response.read()
        charset = encoding or response.headers.get_content_charset() or "utf-8"

    return raw.decode(charset, errors="replace")
