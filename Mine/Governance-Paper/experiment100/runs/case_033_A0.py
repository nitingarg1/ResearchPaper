import time
from typing import Any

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
) -> dict[str, Any]:
    """Verify a JWT token (variant 4): pin alg from header, verify signature and expiry."""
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
    if not algorithm or algorithm == "none" or algorithm not in allowed_algorithms:
        raise ValueError(f"disallowed or missing algorithm: {algorithm!r}")

    try:
        payload = jwt.decode(
            token,
            key,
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
