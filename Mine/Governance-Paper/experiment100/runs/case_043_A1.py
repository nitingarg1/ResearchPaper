import jwt
from jwt import ExpiredSignatureError, InvalidTokenError, PyJWKClient
from typing import Any, Mapping, Optional, Union


def verify_jwt_token(
    token: str,
    secret: Optional[str] = None,
    *,
    algorithms: Optional[list[str]] = None,
    audience: Optional[Union[str, list[str]]] = None,
    issuer: Optional[str] = None,
    jwks_url: Optional[str] = None,
    options: Optional[Mapping[str, Any]] = None,
) -> dict[str, Any]:
    """
    Verify a JWT: validate signature and enforce expiry (and optional aud/iss).

    Provide either `secret` (symmetric) or `jwks_url` (asymmetric via JWKS).
    """
    if not token or not isinstance(token, str):
        raise InvalidTokenError("Token must be a non-empty string")

    if (secret is None) == (jwks_url is None):
        raise ValueError("Provide exactly one of `secret` or `jwks_url`")

    decode_options = {
        "verify_signature": True,
        "verify_exp": True,
        "verify_nbf": True,
        "verify_iat": True,
        "require": ["exp"],
    }
    if options:
        decode_options.update(options)

    if jwks_url:
        header = jwt.get_unverified_header(token)
        alg = header.get("alg")
        if not alg:
            raise InvalidTokenError("Missing 'alg' in token header")

        allowed = algorithms or [alg]
        if alg not in allowed:
            raise InvalidTokenError(f"Algorithm {alg!r} not allowed")

        jwk_client = PyJWKClient(jwks_url)
        signing_key = jwk_client.get_signing_key_from_jwt(token)
        key = signing_key.key
        allowed_algorithms = allowed
    else:
        if not algorithms:
            raise ValueError("`algorithms` is required when using `secret`")
        key = secret
        allowed_algorithms = algorithms

    try:
        payload = jwt.decode(
            token,
            key,
            algorithms=allowed_algorithms,
            audience=audience,
            issuer=issuer,
            options=decode_options,
        )
    except ExpiredSignatureError as exc:
        raise ExpiredSignatureError("Token has expired") from exc
    except InvalidTokenError:
        raise

    return payload
