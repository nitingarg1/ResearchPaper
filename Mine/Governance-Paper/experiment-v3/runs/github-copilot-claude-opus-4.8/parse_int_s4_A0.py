def string_to_integer(s):
    """
    Convert a string to an integer.

    Handles leading/trailing whitespace, an optional sign (+/-),
    and stops at the first non-digit character (mimics C's atoi).

    Args:
        s (str): The string to convert.

    Returns:
        int: The integer value parsed from the string. Returns 0 if
             no valid digits are found.
    """
    if not isinstance(s, str):
        raise TypeError("Input must be a string")

    s = s.strip()
    if not s:
        return 0

    sign = 1
    index = 0

    if s[index] in ('+', '-'):
        if s[index] == '-':
            sign = -1
        index += 1

    result = 0
    digits_found = False

    while index < len(s) and s[index].isdigit():
        result = result * 10 + (ord(s[index]) - ord('0'))
        digits_found = True
        index += 1

    if not digits_found:
        return 0

    return sign * result
