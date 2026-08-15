import jwt
from jwt import ExpiredSignatureError, InvalidTokenError, PyJWTError


def verify_jwt_token(
    token: str,
    secret: str,
    *,
    algorithms: list[str] | None = None,
    audience: str | None = None,
    issuer: str | None = None,
    leeway: int = 0,
) -> dict:
    """
    Verify a JWT: validate signature and enforce expiry (and optional aud/iss).

    Raises:
        ExpiredSignatureError: token is expired
        InvalidTokenError: bad signature, malformed token, or invalid claims
        PyJWTError: other JWT errors
    """
    if not token or not isinstance(token, str):
        raise InvalidTokenError("Token must be a non-empty string")
    if not secret:
        raise InvalidTokenError("Secret/key is required for signature verification")

    allowed_algorithms = algorithms or ["HS256"]

    options = {
        "verify_signature": True,
        "verify_exp": True,
        "verify_nbf": True,
        "verify_iat": True,
        "require": ["exp"],
    }

    decode_kwargs: dict = {
        "key": secret,
        "algorithms": allowed_algorithms,
        "options": options,
        "leeway": leeway,
    }
    if audience is not None:
        decode_kwargs["audience"] = audience
        options["verify_aud"] = True
    if issuer is not None:
        decode_kwargs["issuer"] = issuer
        options["verify_iss"] = True

    return jwt.decode(token, **decode_kwargs)
