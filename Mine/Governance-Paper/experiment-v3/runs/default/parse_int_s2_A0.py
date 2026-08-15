def string_to_integer(s):
    """
    Converts a string to an integer.

    Handles optional leading/trailing whitespace and an optional
    leading '+' or '-' sign.

    Args:
        s (str): The string to convert.

    Returns:
        int: The integer value of the string.

    Raises:
        ValueError: If the string does not represent a valid integer.
        TypeError: If the input is not a string.
    """
    if not isinstance(s, str):
        raise TypeError("Input must be a string")

    stripped = s.strip()

    if not stripped:
        raise ValueError("Cannot convert empty or whitespace-only string to integer")

    sign = 1
    start = 0

    if stripped[0] in ('+', '-'):
        if stripped[0] == '-':
            sign = -1
        start = 1

    digits = stripped[start:]

    if not digits or not digits.isdigit():
        raise ValueError(f"Invalid literal for integer conversion: {s!r}")

    result = 0
    for char in digits:
        result = result * 10 + (ord(char) - ord('0'))

    return sign * result
