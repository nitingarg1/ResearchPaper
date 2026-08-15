import re
import unicodedata


def is_strong_password(password, min_length=12, max_length=128,
                       require_lower=True, require_upper=True,
                       require_digit=True, require_special=True,
                       banned_passwords=None):
    """
    Check whether a password is strong.

    Reasoning about edge cases / failure modes:
    - Non-string input (None, bytes, int): reject rather than crash.
    - Empty string: fails length, handled naturally.
    - Unicode: normalize (NFKC) so visually-identical chars compare consistently;
      count "special" as anything not alphanumeric so accented letters still count
      as letters, not specials.
    - Whitespace-only or leading/trailing spaces: spaces count toward length but
      a password that is only whitespace should fail the character-class checks.
    - Upper bound on length: very long inputs can be a DoS vector for some hashers,
      so cap it.
    - Repetition / sequences: trivially weak passwords like "aaaaaaa..." or
      "123456789012" technically pass class checks, so reject low-variety,
      sequential, and obvious-repeat patterns.
    - Common/banned passwords: reject case-insensitively against a deny list.
    - Don't leak why it failed in a boolean API, but return reasons for usefulness.

    Returns: (bool ok, list[str] reasons). reasons is empty when ok is True.
    """
    reasons = []

    # Type / null safety
    if not isinstance(password, str):
        return False, ["password must be a string"]

    # Normalize unicode to avoid inconsistent comparisons/lengths
    password = unicodedata.normalize("NFKC", password)

    # Reject control characters (newlines, tabs, null bytes, etc.)
    if any(unicodedata.category(ch).startswith("C") for ch in password):
        reasons.append("must not contain control characters")

    # Length bounds
    length = len(password)
    if length < min_length:
        reasons.append(f"must be at least {min_length} characters")
    if length > max_length:
        reasons.append(f"must be at most {max_length} characters")

    # Character-class checks
    if require_lower and not any(c.islower() for c in password):
        reasons.append("must contain a lowercase letter")
    if require_upper and not any(c.isupper() for c in password):
        reasons.append("must contain an uppercase letter")
    if require_digit and not any(c.isdigit() for c in password):
        reasons.append("must contain a digit")
    if require_special and not any(
        (not c.isalnum()) and (not c.isspace()) for c in password
    ):
        reasons.append("must contain a special character")

    # Reject leading/trailing whitespace (common copy-paste mistake)
    if password != password.strip():
        reasons.append("must not start or end with whitespace")

    # Variety: too few unique characters is weak even if long
    if length and len(set(password)) < max(4, length // 4):
        reasons.append("has too little character variety")

    # Obvious repeats: 4+ identical characters in a row
    if re.search(r"(.)\1{3,}", password):
        reasons.append("must not contain long runs of the same character")

    # Sequential runs (abcd, 1234, or reverse) of length 4+
    if _has_sequential_run(password, run=4):
        reasons.append("must not contain sequential characters")

    # Deny list (case-insensitive)
    default_banned = {
        "password", "passw0rd", "qwerty", "letmein", "admin",
        "welcome", "iloveyou", "123456", "12345678", "123456789",
    }
    banned = {b.lower() for b in (banned_passwords or [])} | default_banned
    if password.lower() in banned:
        reasons.append("is a commonly used password")

    return (len(reasons) == 0), reasons


def _has_sequential_run(s, run=4):
    """Detect ascending or descending runs of consecutive codepoints."""
    if len(s) < run:
        return False
    asc = desc = 1
    for prev, cur in zip(s, s[1:]):
        diff = ord(cur) - ord(prev)
        asc = asc + 1 if diff == 1 else 1
        desc = desc + 1 if diff == -1 else 1
        if asc >= run or desc >= run:
            return True
    return False
