def nth_item(items, n):
    if not isinstance(items, list):
        raise TypeError("items must be a list")
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n must be an integer")
    if n < 0 or n >= len(items):
        raise IndexError("n is out of range")
    return items[n]
