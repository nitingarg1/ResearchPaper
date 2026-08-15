def string_to_integer(s):
    """
    Converts a string to an integer.

    Args:
        s (str): The string to convert.

    Returns:
        int: The integer value of the string.

    Raises:
        ValueError: If the string cannot be converted to an integer.
    """
    s = s.strip()
    if not s:
        raise ValueError("Cannot convert empty string to integer")

    sign = 1
    index = 0

    if s[0] in ('+', '-'):
        if s[0] == '-':
            sign = -1
        index = 1

    if index >= len(s):
        raise ValueError(f"Invalid integer string: {s!r}")

    result = 0
    for i in range(index, len(s)):
        char = s[i]
        if not char.isdigit():
            raise ValueError(f"Invalid integer string: {s!r}")
        result = result * 10 + (ord(char) - ord('0'))

    return sign * result
