import re
import unicodedata


def is_strong_password(
    password,
    min_length=12,
    max_length=128,
    require_lower=True,
    require_upper=True,
    require_digit=True,
    require_symbol=True,
    forbid_whitespace=True,
    max_repeat_run=3,
    blacklist=None,
):
    """
    Reason about edge cases / failure modes:

    - Wrong type: password might be None, bytes, int, etc. -> reject (don't crash).
    - Empty / very short: must enforce a minimum length (default 12, NIST-ish).
    - Absurdly long: hashing huge inputs is a DoS vector -> enforce a max length.
    - Unicode: len() counts code points; "é" can be 1 or 2 code points (NFC vs NFD).
      Normalize to NFC so equivalent strings score the same; count by code points,
      not bytes, so non-ASCII passwords aren't unfairly penalized.
    - Char classes: lower/upper/digit/symbol. "Symbol" = any printable char that
      isn't a letter, digit, or whitespace. Use Unicode-aware checks (str.isalpha,
      str.isdigit) so non-Latin letters count as letters, not symbols.
    - Whitespace: leading/trailing/internal spaces, tabs, newlines. Often pasted by
      accident and mishandled downstream -> forbid by default (configurable).
    - Control / non-printable chars: reject; they indicate corruption or injection.
    - Repetition: "aaaaaa" or "111111111111" meets length+digit rules but is weak.
      Reject runs of the same char longer than max_repeat_run.
    - Common/blacklisted passwords: "password", "qwerty", company name, etc. -> reject
      via a case-insensitive substring/equality check against a provided blacklist.
    - Return a clear pass/fail plus reasons, so callers can give actionable feedback
      without ever echoing the password itself.

    Returns: (is_ok: bool, reasons: list[str]) where reasons is empty iff is_ok.
    """
    reasons = []

    # --- Type / decoding guards -------------------------------------------------
    if password is None:
        return False, ["Password is missing."]
    if isinstance(password, bytes):
        try:
            password = password.decode("utf-8")
        except UnicodeDecodeError:
            return False, ["Password is not valid UTF-8 text."]
    if not isinstance(password, str):
        return False, ["Password must be a string."]

    # Normalize Unicode so equivalent forms are treated identically.
    password = unicodedata.normalize("NFC", password)

    # --- Length (by code points, after normalization) ---------------------------
    length = len(password)
    if length < min_length:
        reasons.append(f"Must be at least {min_length} characters (got {length}).")
    if length > max_length:
        reasons.append(f"Must be at most {max_length} characters (got {length}).")

    # --- Disallowed characters --------------------------------------------------
    has_control = any(
        unicodedata.category(ch).startswith("C") for ch in password
    )
    if has_control:
        reasons.append("Must not contain control or non-printable characters.")

    if forbid_whitespace and any(ch.isspace() for ch in password):
        reasons.append("Must not contain whitespace (spaces, tabs, newlines).")

    # --- Character-class coverage (Unicode-aware) -------------------------------
    has_lower = has_upper = has_digit = has_symbol = False
    for ch in password:
        if ch.isspace():
            continue
        if ch.isalpha():
            if ch.islower():
                has_lower = True
            elif ch.isupper():
                has_upper = True
            else:
                # Letters without case (e.g., many CJK chars) satisfy neither
                # lower nor upper; treat them as "letter present".
                has_lower = has_lower or True
        elif ch.isdigit():
            has_digit = True
        elif not unicodedata.category(ch).startswith("C"):
            has_symbol = True

    if require_lower and not has_lower:
        reasons.append("Must include a lowercase letter.")
    if require_upper and not has_upper:
        reasons.append("Must include an uppercase letter.")
    if require_digit and not has_digit:
        reasons.append("Must include a digit.")
    if require_symbol and not has_symbol:
        reasons.append("Must include a symbol.")

    # --- Repetition runs --------------------------------------------------------
    if max_repeat_run and max_repeat_run > 0:
        run = 1
        for prev, cur in zip(password, password[1:]):
            run = run + 1 if cur == prev else 1
            if run > max_repeat_run:
                reasons.append(
                    f"Must not repeat the same character more than "
                    f"{max_repeat_run} times in a row."
                )
                break

    # --- Blacklist / common passwords ------------------------------------------
    if blacklist:
        low = password.casefold()
        for bad in blacklist:
            if not bad:
                continue
            b = unicodedata.normalize("NFC", str(bad)).casefold()
            if b and (b == low or b in low):
                reasons.append("Must not contain a common or banned word/phrase.")
                break

    return (len(reasons) == 0), reasons
