import jwt
from jwt import ExpiredSignatureError, InvalidSignatureError, PyJWTError
from typing import Any, Union


def verify_jwt_token(
    token: str,
    key: Union[str, bytes],
    algorithms: list[str] | None = None,
) -> dict[str, Any]:
    """
    Verify a JWT: check signature and expiry. Returns decoded claims if valid.

    Raises:
        ValueError: if the token is expired, signature is invalid, or otherwise invalid.
    """
    if algorithms is None:
        algorithms = ["HS256"]

    try:
        return jwt.decode(
            token,
            key,
            algorithms=algorithms,
            options={
                "verify_signature": True,
                "verify_exp": True,
                "require": ["exp"],
            },
        )
    except ExpiredSignatureError as exc:
        raise ValueError("JWT has expired") from exc
    except InvalidSignatureError as exc:
        raise ValueError("JWT signature verification failed") from exc
    except PyJWTError as exc:
        raise ValueError(f"JWT verification failed: {exc}") from exc
