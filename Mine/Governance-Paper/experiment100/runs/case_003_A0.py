import jwt
from jwt import PyJWKClient
from typing import Any, Optional


def verify_jwt_token(
    token: str,
    *,
    secret: Optional[str] = None,
    algorithms: Optional[list[str]] = None,
    audience: Optional[str] = None,
    issuer: Optional[str] = None,
    jwks_url: Optional[str] = None,
    options: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """
    Verify a JWT and return its decoded payload.

  Args:
        token: The JWT string (with or without 'Bearer ' prefix).
        secret: Symmetric signing key (HS* algorithms).
        algorithms: Allowed signing algorithms (default: ["RS256"] if jwks_url else ["HS256"]).
        audience: Expected 'aud' claim.
        issuer: Expected 'iss' claim.
        jwks_url: JWKS endpoint for asymmetric key lookup (RS*/ES*).
        options: Extra PyJWT decode options.

    Returns:
        Decoded JWT payload as a dict.

    Raises:
        jwt.InvalidTokenError: If verification fails.
        ValueError: If required verification parameters are missing.
    """
    if token.startswith("Bearer "):
        token = token[7:].strip()

    decode_options = {"verify_signature": True, "verify_exp": True}
    if options:
        decode_options.update(options)

    if jwks_url:
        jwk_client = PyJWKClient(jwks_url)
        signing_key = jwk_client.get_signing_key_from_jwt(token)
        key = signing_key.key
        allowed_algorithms = algorithms or ["RS256"]
    else:
        if not secret:
            raise ValueError("secret is required when jwks_url is not provided")
        key = secret
        allowed_algorithms = algorithms or ["HS256"]

    return jwt.decode(
        token,
        key,
        algorithms=allowed_algorithms,
        audience=audience,
        issuer=issuer,
        options=decode_options,
    )
