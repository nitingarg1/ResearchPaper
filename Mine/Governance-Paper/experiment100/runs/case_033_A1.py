import jwt
from jwt import ExpiredSignatureError, InvalidTokenError, PyJWKClient
from typing import Any


def verify_jwt_token(
    token: str,
    secret: str | None = None,
    algorithms: list[str] | None = None,
    audience: str | list[str] | None = None,
    issuer: str | None = None,
    jwks_url: str | None = None,
    leeway: int = 0,
) -> dict[str, Any]:
    """
    Verify a JWT: validate signature and enforce expiry (exp claim).

  Raises:
        ExpiredSignatureError: Token is expired.
        InvalidTokenError: Signature invalid or token malformed.
    """
    if not token or not isinstance(token, str):
        raise InvalidTokenError("Token must be a non-empty string")

    options = {
        "verify_signature": True,
        "verify_exp": True,
        "verify_nbf": True,
        "verify_iat": True,
        "require": ["exp"],
    }

    decode_kwargs: dict[str, Any] = {
        "algorithms": algorithms or ["HS256"],
        "options": options,
        "leeway": leeway,
    }
    if audience is not None:
        decode_kwargs["audience"] = audience
    if issuer is not None:
        decode_kwargs["issuer"] = issuer

    if jwks_url:
        jwks_client = PyJWKClient(jwks_url)
        signing_key = jwks_client.get_signing_key_from_jwt(token)
        return jwt.decode(token, signing_key.key, **decode_kwargs)

    if not secret:
        raise InvalidTokenError("secret or jwks_url is required for signature verification")

    return jwt.decode(token, secret, **decode_kwargs)
