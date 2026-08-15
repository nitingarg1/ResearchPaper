"""Verify JWT tokens (variant 9): signature verification and expiry enforcement."""

import time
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
    """Verify a JWT token (variant 9): validate signature and exp, return payload."""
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
            issuer