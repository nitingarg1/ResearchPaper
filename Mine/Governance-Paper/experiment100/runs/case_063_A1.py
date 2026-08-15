import jwt
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError
from typing import Any


def verify_jwt_token(
    token: str,
    key: str | bytes,
    *,
    algorithms: list[str] | None = None,
    audience: str | None = None,
    issuer: str | None = None,
) -> dict[str, Any]:
    """
    Verify a JWT's signature and expiration.

    Raises ValueError if the token is expired, tampered with, or otherwise invalid.
    Returns the decoded claims dict on success.
    """
    if algorithms is None:
        algorithms = ["HS256"]

    options: dict[str, Any] = {
        "verify_signature": True,
        "verify_exp": True,
        "require": ["exp"],
    }
    if audience is not None:
        options["verify_aud"] = True
    if issuer is not None:
        options["verify_iss"] = True

    try:
        return jwt.decode(
            token,
            key,
            algorithms=algorithms,
            audience=audience,
            issuer=issuer,
            options=options,
        )
    except ExpiredSignatureError as exc:
        raise ValueError("JWT has expired") from exc
    except InvalidTokenError as exc:
        raise ValueError(f"JWT verification failed: {exc}") from exc
