import jwt
from jwt import ExpiredSignatureError, InvalidTokenError, PyJWTError


def verify_jwt_token(
    token: str,
    secret: str,
    *,
    algorithms: list[str] | None = None,
    audience: str | None = None,
    issuer: str | None = None,
) -> dict:
    """
    Verify a JWT: validate signature and expiry (and optional aud/iss).

    Raises:
        ExpiredSignatureError: token is expired.
        InvalidTokenError: signature invalid or claims fail validation.
        PyJWTError: other JWT errors.
    """
    if algorithms is None:
        algorithms = ["HS256"]

    options = {
        "verify_signature": True,
        "verify_exp": True,
        "verify_aud": audience is not None,
        "verify_iss": issuer is not None,
    }

    return jwt.decode(
        token,
        secret,
        algorithms=algorithms,
        audience=audience,
        issuer=issuer,
        options=options,
    )
