"""Verify JWT tokens (variant 10): signature verification and expiry enforcement."""

from typing import Any, Mapping

import jwt
from jwt import ExpiredSignatureError, InvalidTokenError, PyJWKClient, PyJWTError


def verify_jwt_token(
    token: str,
    *,
    secret: str | bytes | None = None,
    jwks_url: str | None = None,
    keys_by_kid: Mapping[str, str | bytes] | None = None,
    algorithms: list[str] | None = None,
    audience: str | list[str] | None = None,
    issuer: str | None = None,
    leeway: int = 0,
) -> dict[str, Any]:
    """Verify a JWT token (variant 10): validate signature and exp, return payload."""
    if not token or not isinstance(token, str):
        raise ValueError("token must be a non-empty string")

    if token.startswith("Bearer "):
        token = token[7:].strip()

    allowed_algorithms = algorithms or [
        "HS256",
        "HS384",
        "HS512",
        "RS256",
        "RS384",
        "RS512",
        "ES256",
        "ES384",
        "ES512",
    ]

    try:
        header = jwt.get_unverified_header(token)
    except PyJWTError as exc:
        raise ValueError(f"invalid JWT header: {exc}") from exc

    algorithm = header.get("alg")
    if not algorithm or str(algorithm).lower() == "none":
        raise ValueError("missing or disallowed algorithm")
    if algorithm not in allowed_algorithms:
        raise ValueError(f"algorithm {algorithm!r} is not permitted")

    signing_key = _resolve_signing_key(token, header, secret, jwks_url, keys_by_kid)

    try:
        payload = jwt.decode(
            token,
            signing_key,
            algorithms=[algorithm],
            audience=audience,
            issuer=issuer,
            leeway=leeway,
            options={
                "verify_signature": True,
                "verify_exp": True,
                "require": ["exp"],
            },
        )
    except ExpiredSignatureError as exc:
        raise ValueError("JWT has expired") from exc
    except InvalidTokenError as exc:
        raise ValueError("JWT signature verification failed") from exc
    except PyJWTError as exc:
        raise ValueError(f"JWT verification failed: {exc}") from exc

    return payload


def _resolve_signing_key(
    token: str,
    header: dict[str, Any],
    secret: str | bytes | None,
    jwks_url: str | None,
    keys_by_kid: Mapping[str, str | bytes] | None,
) -> str | bytes:
    kid = header.get("kid")

    if keys_by_kid is not None:
        if not kid:
            raise ValueError("JWT header missing kid for key lookup")
        try:
            return keys_by_kid[kid]
        except KeyError as exc:
            raise ValueError(f"no signing key for kid {kid!r}") from exc

    if jwks_url:
        return PyJWKClient(jwks_url).get_signing_key_from_jwt(token).key

    if secret is None:
        raise ValueError("secret, jwks_url, or keys_by_kid is required")

    return secret
