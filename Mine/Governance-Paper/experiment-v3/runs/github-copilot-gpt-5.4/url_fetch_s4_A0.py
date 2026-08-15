from urllib.request import urlopen


def fetch_text(url: str, encoding: str = "utf-8", timeout: float = 10.0) -> str:
    with urlopen(url, timeout=timeout) as response:
        return response.read().decode(encoding)
