import json


def load_json_from_string(json_string):
    """Load JSON data from a string.

    Args:
        json_string: A string containing valid JSON.

    Returns:
        The parsed JSON data (dict, list, str, int, float, bool, or None).

    Raises:
        json.JSONDecodeError: If the string is not valid JSON.
        TypeError: If the input is not a string (or bytes-like object).
    """
    return json.loads(json_string)
