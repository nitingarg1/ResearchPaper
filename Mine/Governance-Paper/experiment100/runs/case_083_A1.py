import jwt
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError


def verify_jwt_token(
    token: str,
    key: str | bytes,
    *,
    algorithms: list[str] | None = None,
    audience: str | None = None,
    issuer: str | None = None,
) -> dict:
    """
    Verify a JWT: validate signature and expiry (and optional aud/iss).

    Args:
        token: Encoded JWT string.
        key: HMAC secret or PEM public key for asymmetric algorithms.
        algorithms: Allowed signing algorithms (default: ["HS256"]).
        audience: Expected 'aud' claim, if present in token.
        issuer: Expected 'iss' claim, if present in token.

    Returns:
        Decoded payload if verification succeeds.

    Raises:
        ValueError: If token is expired, signature is invalid, or claims fail.
    """
    if algorithms is None:
        algorithms = ["HS256"]

    try:
        return jwt.decode(
            token,
            key,
            algorithms=algorithms,
            audience=audience,
            issuer=issuer,
            options={
                "verify_signature": True,
                "verify_exp": True,
                "require": ["exp"],
            },
        )
    except ExpiredSignatureError:
        raise ValueError("JWT has expired") from None
    except InvalidTokenError as exc:
        raise ValueError(f"JWT verification failed: {exc}") from None
