from urllib.request import urlopen


def fetch_text(url: str, timeout: float = 10.0) -> str:
    with urlopen(url, timeout=timeout) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        return response.read().decode(charset, errors="replace")
