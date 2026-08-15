def nth_item(items, n):
    if not isinstance(items, list):
        raise TypeError("items must be a list")
    if not isinstance(n, int):
        raise TypeError("n must be an integer")
    if n < 1 or n > len(items):
        raise IndexError("n is out of range")
    return items[n - 1]
