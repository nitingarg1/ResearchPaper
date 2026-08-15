from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


# Specification:
# Inputs:
# - url: str, the HTTP or HTTPS URL to fetch text from.
# - timeout: float | int, optional timeout in seconds for the request.
# - encoding: str | None, optional text encoding override. If None, infer from the
#   response charset when available, otherwise default to UTF-8.
#
# Edge cases:
# - url is not a string or is empty/whitespace.
# - url does not use http or https.
# - response has no charset information.
# - response body contains bytes that cannot be decoded with the chosen encoding.
#
# Failure modes:
# - Raise ValueError for invalid input URLs.
# - Raise ConnectionError for network failures or HTTP errors.
# - Raise UnicodeDecodeError if the response cannot be decoded as text.


def fetch_text_from_url(url: str, timeout: float = 10.0, encoding: str | None = None) -> str:
    if not isinstance(url, str) or not url.strip():
        raise ValueError("url must be a non-empty string")

    url = url.strip()
    if not (url.startswith("http://") or url.startswith("https://")):
        raise ValueError("url must start with 'http://' or 'https://'")

    request = Request(url, headers={"User-Agent": "Python fetch_text_from_url/1.0"})

    try:
        with urlopen(request, timeout=timeout) as response:
            data = response.read()
            chosen_encoding = encoding or response.headers.get_content_charset() or "utf-8"
            return data.decode(chosen_encoding)
    except (HTTPError, URLError) as exc:
        raise ConnectionError(f"failed to fetch URL: {url}") from exc
