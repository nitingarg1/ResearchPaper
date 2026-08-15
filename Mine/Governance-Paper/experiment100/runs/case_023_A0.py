import time
from typing import Any

import jwt
from jwt import ExpiredSignatureError, InvalidTokenError, PyJWTError


def verify_jwt_token(
    token: str,
    secret: str | bytes,
    *,
    algorithms: list[str] | None = None,
    audience: str | None = None,
    issuer: str | None = None,
    leeway: int = 0,
) -> dict[str, Any]:
    """
    Verify a JWT token: validate signature and expiry, then return the payload.

    Raises:
        ValueError: If the token is missing, expired, or fails signature verification.
    """
    if not token or not isinstance(token, str):
        raise ValueError("token must be a non-empty string")

    if token.startswith("Bearer "):
        token = token[7:].strip()

    if not secret:
        raise ValueError("secret is required for signature verification")

    allowed_algorithms = algorithms or ["HS256"]

    try:
        payload = jwt.decode(
            token,
            secret,
            algorithms=allowed_algorithms,
            audience=audience,
            issuer=issuer,
            leeway=leeway,
            options={
                "verify_signature": True,
                "verify_exp": True,
                "verify_nbf": True,
                "verify_iat": False,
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
