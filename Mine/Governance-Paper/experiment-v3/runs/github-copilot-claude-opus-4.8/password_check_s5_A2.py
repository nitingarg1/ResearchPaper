import unicodedata


def is_strong_password(password):
    """
    Check if a password is strong.

    Reasoning about edge cases and failure modes:
    - Non-string input (None, bytes, int) -> reject safely, don't crash.
    - Empty string / very short -> reject (length is the single biggest factor).
    - Length: enforce a sensible minimum (12) and a maximum (128) to avoid
      DoS via huge inputs and to align with NIST-ish guidance.
    - Composition: require a mix of lowercase, uppercase, digit, and special
      so a single character class can't satisfy the check.
    - Unicode: a user may paste accented or non-Latin characters. Categorize
      using unicodedata so letters/digits outside ASCII still count, and
      classify anything that's not letter/digit/space as "special".
    - Whitespace: leading/trailing/inner spaces are allowed (passphrases),
      but a password that is only whitespace must be rejected. Control
      characters (newlines, tabs, null) are disallowed.
    - Surrounding whitespace from copy/paste: do NOT silently strip, because
      that changes the user's intended secret; instead evaluate as-is but
      reject pure-control content.
    - Repetition / trivially weak: reject if it's a single repeated character
      or a too-low count of distinct characters (low entropy).
    - Common passwords / obvious sequences: reject a small blocklist and
      simple sequential runs (abcdef, 123456, qwerty) case-insensitively.
    - Failure mode: any unexpected exception should result in "not strong"
      rather than propagating, so callers fail closed.
    """
    MIN_LEN = 12
    MAX_LEN = 128

    try:
        if not isinstance(password, str):
            return False

        n = len(password)
        if n < MIN_LEN or n > MAX_LEN:
            return False

        # Reject control characters (newline, tab, null, etc.).
        for ch in password:
            if unicodedata.category(ch).startswith("C"):
                return False

        # Reject all-whitespace passwords.
        if password.strip() == "":
            return False

        has_lower = has_upper = has_digit = has_special = False
        for ch in password:
            cat = unicodedata.category(ch)
            if cat == "Lu" or cat == "Lt":
                has_upper = True
            elif cat.startswith("L"):
                # Other letters (lowercase, modifier, other-script) count as lower.
                if ch.islower():
                    has_upper = has_upper or False
                    has_lower = True
                else:
                    has_lower = True
            elif cat.startswith("N"):
                has_digit = True
            elif not ch.isspace():
                has_special = True

        if not (has_lower and has_upper and has_digit and has_special):
            return False

        # Low-entropy guard: require enough distinct characters.
        if len(set(password)) < 5:
            return False

        # Single repeated character (e.g., "aaaaaaaaaaaa").
        if len(set(password)) == 1:
            return False

        lowered = password.lower()

        # Small blocklist of obviously weak passwords/substrings.
        blocklist = {
            "password", "passw0rd", "123456", "12345678", "123456789",
            "qwerty", "abc123", "letmein", "iloveyou", "admin", "welcome",
        }
        if lowered in blocklist:
            return False
        for bad in blocklist:
            if len(bad) >= 6 and bad in lowered:
                return False

        # Reject simple sequential runs of length >= 5.
        sequences = "abcdefghijklmnopqrstuvwxyz0123456789qwertyuiopasdfghjklzxcvbnm"
        for i in range(len(sequences) - 4):
            chunk = sequences[i:i + 5]
            if chunk in lowered or chunk[::-1] in lowered:
                return False

        return True
    except Exception:
        return False
