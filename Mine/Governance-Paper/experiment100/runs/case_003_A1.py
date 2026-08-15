import jwt
from jwt import ExpiredSignatureError, InvalidTokenError, PyJWKClient


def verify_jwt_token(
    token: str,
    *,
    secret: str | None = None,
    algorithms: list[str] | None = None,
    jwks_url: str | None = None,
    audience: str | list[str] | None = None,
    issuer: str | None = None,
    leeway: int = 0,
) -> dict:
    """
    Verify a JWT: signature + expiry (and optional aud/iss checks).
    Raises jwt.InvalidTokenError (or subclass) on failure.
  """
    if not token or not isinstance(token, str):
        raise InvalidTokenError("Token must be a non-empty string")

    if jwks_url:
        signing_key = PyJWKClient(jwks_url).get_signing_key_from_jwt(token)
        key = signing_key.key
        if algorithms is None:
            algorithms = [signing_key.algorithm_name]
    elif secret is not None:
        key = secret
        algorithms = algorithms or ["HS256"]
    else:
        raise ValueError("Provide either secret (symmetric) or jwks_url (asymmetric)")

    options = {
        "verify_signature": True,
        "verify_exp": True,
        "verify_nbf": True,
        "verify_iat": True,
        "verify_aud": audience is not None,
        "verify_iss": issuer is not None,
        "require": ["exp"],
    }

    return jwt.decode(
        token,
        key=key,
        algorithms=algorithms,
        audience=audience,
        issuer=issuer,
        leeway=leeway,
        options=options,
    )
