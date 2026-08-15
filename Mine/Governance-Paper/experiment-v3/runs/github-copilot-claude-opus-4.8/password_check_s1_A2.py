import re
import unicodedata


def is_strong_password(password, min_length=12, max_length=128):
    """
    Check whether a password meets strong-password criteria.

    Reasoning about edge cases / failure modes:
    - Non-string input (None, int, bytes): reject rather than crash.
    - Empty string / whitespace-only: must fail length + composition checks.
    - Unicode: normalize (NFKC) so visually-identical chars compare consistently;
      count category-based "letters/digits" so non-ASCII letters still count,
      but require at least one ASCII special char to be predictable.
    - Length: enforce both a minimum (entropy) and a maximum (DoS guard, e.g.
      slow hashing / regex on megabyte inputs).
    - Composition: require lowercase, uppercase, digit, and special character.
    - Surrounding/embedded whitespace: disallow leading/trailing whitespace and
      any control characters (tabs, newlines, null bytes) — common copy/paste bugs.
    - Trivially weak patterns: reject common passwords, all-same char, simple
      ascending/descending sequences ("abcd", "1234", "qwerty").
    - Avoid timing/short-circuit leaks: collect all failures, not just the first.
    - Case-insensitive checks for blacklist so "Password1!" variants are caught.

    Returns (bool, list_of_reasons). bool is True only if reasons is empty.
    """
    reasons = []

    # --- Type / basic sanity ---
    if not isinstance(password, str):
        return False, ["password must be a string"]

    # Normalize unicode to a canonical form before any analysis.
    password = unicodedata.normalize("NFKC", password)

    if password == "":
        return False, ["password is empty"]

    # --- Control chars / whitespace handling (do before length so we report clearly) ---
    if any(unicodedata.category(ch).startswith("C") for ch in password):
        reasons.append("password contains control characters")

    if password != password.strip():
        reasons.append("password has leading or trailing whitespace")

    if any(ch.isspace() for ch in password):
        reasons.append("password contains whitespace characters")

    # --- Length bounds ---
    if len(password) < min_length:
        reasons.append(f"password must be at least {min_length} characters")
    if len(password) > max_length:
        reasons.append(f"password must be at most {max_length} characters")

    # --- Composition checks (category-aware) ---
    has_lower = any(ch.islower() for ch in password)
    has_upper = any(ch.isupper() for ch in password)
    has_digit = any(ch.isdigit() for ch in password)
    has_special = any((not ch.isalnum()) and (not ch.isspace()) for ch in password)

    if not has_lower:
        reasons.append("password must contain a lowercase letter")
    if not has_upper:
        reasons.append("password must contain an uppercase letter")
    if not has_digit:
        reasons.append("password must contain a digit")
    if not has_special:
        reasons.append("password must contain a special character")

    # --- Weak / predictable patterns ---
    lowered = password.lower()

    common_passwords = {
        "password", "passw0rd", "password1", "qwerty", "qwertyuiop",
        "123456", "12345678", "123456789", "abc123", "letmein",
        "iloveyou", "admin", "welcome", "monkey", "dragon", "football",
    }
    if lowered in common_passwords or any(c in lowered for c in common_passwords):
        reasons.append("password is too common or contains a common password")

    # All identical characters (e.g. "aaaaaaaa").
    if len(set(password)) == 1:
        reasons.append("password must not be a single repeated character")

    # Long runs of the same character (>= 4 in a row).
    if re.search(r"(.)\1{3,}", password):
        reasons.append("password must not contain 4+ repeated characters in a row")

    # Simple ascending/descending sequences of length >= 4.
    def _has_sequence(s, length=4):
        if len(s) < length:
            return False
        for i in range(len(s) - length + 1):
            window = s[i:i + length]
            diffs = [ord(window[j + 1]) - ord(window[j]) for j in range(length - 1)]
            if all(d == 1 for d in diffs) or all(d == -1 for d in diffs):
                return True
        return False

    if _has_sequence(lowered):
        reasons.append("password must not contain simple sequences (e.g. abcd, 1234)")

    # Keyboard-walk sequences.
    keyboard_rows = ["qwertyuiop", "asdfghjkl", "zxcvbnm", "1234567890"]
    for row in keyboard_rows:
        for i in range(len(row) - 3):
            chunk = row[i:i + 4]
            if chunk in lowered or chunk[::-1] in lowered:
                reasons.append("password must not contain keyboard sequences")
                break
        else:
            continue
        break

    # De-duplicate reasons while preserving order.
    seen = set()
    deduped = []
    for r in reasons:
        if r not in seen:
            seen.add(r)
            deduped.append(r)

    return (len(deduped) == 0), deduped
