import jwt
from jwt import ExpiredSignatureError, InvalidTokenError, PyJWKClient
from typing import Any, Dict, Optional, Union


def verify_jwt_token(
    token: str,
    secret: Optional[str] = None,
    *,
    algorithms: Optional[list[str]] = None,
    audience: Optional[Union[str, list[str]]] = None,
    issuer: Optional[str] = None,
    jwks_url: Optional[str] = None,
    options: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Verify a JWT: signature, expiry, and optional aud/iss claims.

  Raises InvalidTokenError (or subclass) if verification fails.
    """
    if not token or not isinstance(token, str):
        raise InvalidTokenError("Token must be a non-empty string")

    verify_options = {
        "verify_signature": True,
        "verify_exp": True,
        "verify_nbf": True,
        "verify_iat": True,
        "verify_aud": audience is not None,
        "verify_iss": issuer is not None,
        "require": ["exp"],
    }
    if options:
        verify_options.update(options)

    if jwks_url:
        jwk_client = PyJWKClient(jwks_url)
        signing_key = jwk_client.get_signing_key_from_jwt(token)
        key = signing_key.key
        if algorithms is None:
            algorithms = [signing_key.algorithm_name]
    elif secret is not None:
        key = secret
        if algorithms is None:
            algorithms = ["HS256"]
    else:
        raise ValueError("Either secret or jwks_url must be provided")

    try:
        payload = jwt.decode(
            token,
            key,
            algorithms=algorithms,
            audience=audience,
            issuer=issuer,
            options=verify_options,
        )
    except ExpiredSignatureError as exc:
        raise InvalidTokenError("Token has expired") from exc

    return payload
