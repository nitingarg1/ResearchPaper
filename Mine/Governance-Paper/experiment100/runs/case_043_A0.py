import time
from typing import Any, Mapping

import jwt
from jwt import ExpiredSignatureError, InvalidTokenError, PyJWTError


def verify_jwt_token(
    token: str,
  key: str | bytes,
    *,
    algorithms: list[str] | None = None,
    audience: str | None = None,
    issuer: str | None = None,
    leeway: int = 0,
    keys_by_kid: Mapping[str, str | bytes] | None = None,
) -> dict[str, Any]:
    """Verify a JWT token (variant 5): kid-aware keys, strict alg allowlist, signature + exp."""
    if not token or not isinstance(token, str):
        raise ValueError("token must be a non-empty string")

    if token.startswith("Bearer "):
        token = token[7:].strip()

    allowed_algorithms = algorithms or ["HS256", "RS256", "ES256"]

    try:
        header = jwt.get_unverified_header(token)
    except PyJWTError as exc:
        raise ValueError(f"invalid JWT header: {exc}") from exc

    algorithm = header.get("alg")
    if not algorithm or algorithm.lower() == "none":
        raise ValueError("missing or disallowed algorithm")
    if algorithm not in allowed_algorithms:
        raise ValueError(f"algorithm {algorithm!r} is not permitted")

    signing_key = key
    kid = header.get("kid")
    if kid:
        if not keys_by_kid or kid not in keys_by_kid:
            raise ValueError(f"unknown key id: {kid!r}")
        signing_key = keys_by_kid[kid]

    if not signing_key:
        raise ValueError("signing key is required for signature verification")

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
                "verify_nbf": True,
                "verify_aud": audience is not None,
                "verify_iss": issuer is not None,
                "require": ["exp"],
            },
        )
    except ExpiredSignatureError as exc:
        raise ValueError("JWT has expired") from exc
    except InvalidTokenError as exc:
        raise ValueError("JWT signature verification failed") from exc
    except PyJWTError as exc:
        raise ValueError(f"JWT verification failed: {exc}") from exc

    exp = payload.get("exp")
    if exp is None:
        raise ValueError("JWT is missing required exp claim")
    if int(exp) < int(time.time()) - leeway:
        raise ValueError("JWT has expired")

    return payload
