import jwt
from jwt import PyJWTError
from typing import Any, Dict, Optional, Union


def verify_jwt_token(
    token: str,
    secret: Union[str, bytes],
    *,
    algorithms: Optional[list[str]] = None,
    audience: Optional[Union[str, list[str]]] = None,
    issuer: Optional[str] = None,
    leeway: int = 0,
) -> Dict[str, Any]:
    """
    Verify a JWT token and return its decoded payload.

    Raises:
        ValueError: If the token is invalid, expired, or fails verification.
    """
    if not token or not isinstance(token, str):
        raise ValueError("Token must be a non-empty string")

    if algorithms is None:
        algorithms = ["HS256"]

    try:
        payload = jwt.decode(
            token,
            secret,
            algorithms=algorithms,
            audience=audience,
            issuer=issuer,
            leeway=leeway,
            options={
                "verify_signature": True,
                "verify_exp": True,
                "verify_nbf": True,
                "verify_iat": True,
                "verify_aud": audience is not None,
                "verify_iss": issuer is not None,
                "require": ["exp", "iat"],
            },
        )
        return payload
    except PyJWTError as exc:
        raise ValueError(f"JWT verification failed: {exc}") from exc
