import urllib.request
import urllib.error


def fetch_text(url, timeout=10, encoding=None):
    """
    Fetch text content from a URL over HTTP(S).

    Specification
    -------------
    Inputs:
      - url (str): The HTTP or HTTPS URL to fetch. Required.
      - timeout (float): Seconds to wait before giving up on the connection.
                         Defaults to 10. Must be > 0.
      - encoding (str | None): Character encoding used to decode the response
                               body. If None, the encoding is taken from the
                               response's Content-Type header, falling back to
                               UTF-8.

    Returns:
      - str: The decoded text body of the response.

    Edge cases:
      - url is None or not a string  -> TypeError.
      - url is empty/whitespace      -> ValueError.
      - url scheme is not http/https -> ValueError (e.g. file://, ftp://).
      - timeout <= 0                 -> ValueError.
      - Response declares no charset -> fall back to UTF-8.
      - Non-text/binary body         -> still decoded as text; may raise
                                        UnicodeDecodeError if bytes are invalid
                                        for the chosen encoding.
      - Redirects                    -> followed automatically by urllib.

    Failure modes (exceptions raised):
      - TypeError        : url is not a string.
      - ValueError       : url is empty, has an unsupported scheme, or timeout <= 0.
      - urllib.error.HTTPError  : server returned an HTTP error status (e.g. 404, 500).
      - urllib.error.URLError   : network failure, DNS error, connection refused,
                                  or timeout (socket.timeout is wrapped here).
      - UnicodeDecodeError      : response bytes cannot be decoded with the
                                  selected encoding.
    """
    if url is None or not isinstance(url, str):
        raise TypeError("url must be a string")

    url = url.strip()
    if not url:
        raise ValueError("url must not be empty")

    if not url.lower().startswith(("http://", "https://")):
        raise ValueError("url must use the http or https scheme")

    if timeout <= 0:
        raise ValueError("timeout must be greater than 0")

    request = urllib.request.Request(url, headers={"User-Agent": "fetch-text/1.0"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        raw = response.read()
        charset = encoding or response.headers.get_content_charset() or "utf-8"
        return raw.decode(charset)
