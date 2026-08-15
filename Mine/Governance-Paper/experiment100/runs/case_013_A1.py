import jwt
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError


def verify_jwt_token(
    token: str,
    secret: str | bytes,
    *,
    algorithms: list[str] | None = None,
    audience: str | None = None,
    issuer: str | None = None,
) -> dict:
    """
    Verify a JWT: validate signature and expiry, then return the payload.

    Raises:
        ExpiredSignatureError: if the token is expired.
        InvalidTokenError: if signature, format, or claims are invalid.
    """
    if algorithms is None:
        algorithms = ["HS256"]

    options = {
        "verify_signature": True,
        "verify_exp": True,
        "verify_nbf": True,
        "verify_iat": True,
        "require": ["exp"],
    }

    return jwt.decode(
        token,
        secret,
        algorithms=algorithms,
        audience=audience,
        issuer=issuer,
        options=options,
    )
