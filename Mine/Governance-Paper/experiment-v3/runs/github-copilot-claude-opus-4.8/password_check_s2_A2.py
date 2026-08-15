import unicodedata


def is_strong_password(password, min_length=12, max_length=128):
    """
    Check whether a password is strong.

    Returns (is_strong: bool, reasons: list[str]).
    `reasons` is empty when the password passes; otherwise it lists every
    failed requirement so callers can give actionable feedback.

    Reasoning about edge cases / failure modes (kept brief):
      - Non-string input (None, bytes, int): reject instead of crashing.
      - Empty string / whitespace-only: must fail length + content checks.
      - Unicode: normalize (NFKC) so visually identical strings compare
        consistently; count categories via unicodedata, not ASCII ranges,
        so accented letters and non-Latin scripts count as letters.
      - Leading/trailing whitespace: do NOT strip silently (it's part of the
        secret), but reject if the whole thing is blank.
      - Length: enforce a sensible minimum (entropy) AND a maximum to avoid
        DoS via hashing absurdly long inputs.
      - "Symbol" detection: anything that isn't a letter, digit, or
        whitespace-control counts as a symbol (covers !@#, emoji, etc.).
      - Common/breached passwords and trivial repeats/sequences should be
        rejected even if they technically meet character class rules.
      - Avoid logging the password; never raise on its contents.
    """
    reasons = []

    # 1. Type / null safety.
    if not isinstance(password, str):
        return False, ["Password must be a string."]

    # 2. Normalize Unicode for consistent counting/comparison.
    pw = unicodedata.normalize("NFKC", password)

    # 3. Reject empty or whitespace-only.
    if len(pw) == 0:
        return False, ["Password must not be empty."]
    if pw.strip() == "":
        return False, ["Password must not be only whitespace."]

    # 4. Length bounds.
    if len(pw) < min_length:
        reasons.append(f"Password must be at least {min_length} characters.")
    if len(pw) > max_length:
        reasons.append(f"Password must be at most {max_length} characters.")

    # 5. Character-class coverage using Unicode categories.
    has_lower = has_upper = has_digit = has_symbol = False
    for ch in pw:
        cat = unicodedata.category(ch)  # e.g. 'Lu', 'Ll', 'Nd', 'Po'
        if cat == "Ll":
            has_lower = True
        elif cat == "Lu" or cat == "Lt":
            has_upper = True
        elif cat.startswith("N"):  # Nd, Nl, No
            has_digit = True
        elif not (cat.startswith("L") or cat.startswith("Z") or cat.startswith("C")):
            # Not a letter, not a separator, not a control/format char -> symbol.
            has_symbol = True
        elif cat.startswith("L"):
            # Letter from a script without explicit case (e.g. CJK):
            # count it toward "letter" presence so such scripts aren't penalized.
            has_lower = True

    if not has_lower:
        reasons.append("Password must contain at least one lowercase/letter character.")
    if not has_upper:
        reasons.append("Password must contain at least one uppercase character.")
    if not has_digit:
        reasons.append("Password must contain at least one digit.")
    if not has_symbol:
        reasons.append("Password must contain at least one symbol.")

    # 6. Reject trivially weak patterns regardless of class coverage.
    lowered = pw.lower()

    common = {
        "password", "passw0rd", "qwerty", "azerty", "letmein", "admin",
        "welcome", "iloveyou", "monkey", "dragon", "123456", "12345678",
        "123456789", "1234567890", "111111", "000000", "abc123", "password1",
        "qwerty123", "changeme", "secret",
    }
    if lowered in common or lowered.strip() in common:
        reasons.append("Password is too common.")

    if len(set(pw)) == 1:
        reasons.append("Password must not be a single repeated character.")

    if _has_long_run(pw, run=4):
        reasons.append("Password must not contain 4+ identical characters in a row.")

    if _has_sequence(lowered, run=4):
        reasons.append("Password must not contain long ascending/descending sequences.")

    # Deduplicate while preserving order.
    seen = set()
    deduped = []
    for r in reasons:
        if r not in seen:
            seen.add(r)
            deduped.append(r)

    return (len(deduped) == 0), deduped


def _has_long_run(s, run=4):
    if len(s) < run:
        return False
    count = 1
    for i in range(1, len(s)):
        count = count + 1 if s[i] == s[i - 1] else 1
        if count >= run:
            return True
    return False


def _has_sequence(s, run=4):
    if len(s) < run:
        return False
    asc = desc = 1
    for i in range(1, len(s)):
        diff = ord(s[i]) - ord(s[i - 1])
        asc = asc + 1 if diff == 1 else 1
        desc = desc + 1 if diff == -1 else 1
        if asc >= run or desc >= run:
            return True
    return False
