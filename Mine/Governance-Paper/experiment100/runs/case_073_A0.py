"""Verify JWT tokens (variant 8): staged validation, cached JWKS, strict signature and expiry."""

import time
from dataclasses import dataclass, field
from typing import Any, Mapping

import jwt
from jwt import ExpiredSignatureError, InvalidTokenError, PyJWKClient, PyJWTError


@dataclass
class _JwksCache:
    url: str
    ttl_seconds: float = 300.0
    client: PyJWKClient = field(init=False)
    _refreshed_at: float = field(default=0.0, init=False)

    def __post_init__(self) -> None:
        self.client = PyJWKClient(self.url, cache_keys=True)
        self._refreshed_at = time.monotonic()

    def signing_key(self, token: str) -> Any:
        now = time.monotonic()
        if now - self._refreshed_at > self.ttl_seconds:
            self.client = PyJWKClient(self.url, cache_keys=True)
            self._refreshed_at = now
        return self.client.get_signing_key_from_jwt(token).key


@dataclass(frozen=True)
class JwtVerificationPolicy:
    """JWT verification policy (variant 8)."""

    secret: str | bytes | None = None
    jwks_url: str | None = None
    keys_by_kid: Mapping[str, str | bytes] | None = None
    algorithms: tuple[str, ...] = ("HS256", "HS384", "HS512", "RS256", "RS384", "RS512")
    audience: str | list[str] | None = None
    issuer: str | None = None
    leeway: int = 0


_jwks_caches: dict[str, _JwksCache] = {}


def _strip_bearer(token: str) -> str:
    return token[7:].strip() if token.startswith("Bearer ") else token.strip()


def _parse_header(token: str) -> dict[str, Any]:
    try:
        header = jwt.get_unverified_header(token)
    except PyJWTError as exc:
        raise ValueError(f"invalid JWT header: {exc}") from exc

    alg = header.get("alg")
    if not alg or str(alg).lower() == "none":
        raise ValueError("missing or disallowed algorithm")
    return header


def _resolve_signing_key(
    token: str,
    header: dict[str, Any],
    policy: JwtVerificationPolicy,
) -> str | bytes:
    alg = header["alg"]
    if alg not in policy.algorithms:
        raise ValueError(f"algorithm {alg!r} is not permitted")

    kid = header.get("kid")
    if policy.keys_by_kid is not None:
        if not kid or kid not in policy.keys_by_kid:
            raise ValueError(f"unknown key id: {kid!r}")
        return policy.keys_by_kid[kid]

    if policy.jwks_url:
        cache = _jwks_caches.setdefault(policy.jwks_url, _JwksCache(policy.jwks_url))
        return cache.signing_key(token)

    if policy.secret is not None:
        return policy.secret

    raise ValueError("provide secret, jwks_url, or keys_by_kid for signature verification")


def _verify_signature_and_claims(
    token: str,
    signing_key: str | bytes,
    algorithm: str,
    policy: JwtVerificationPolicy,
) -> dict[str, Any]:
    try:
        return jwt.decode(
            token,
            signing_key,
            algorithms=[algorithm],
            audience=policy.audience,
            issuer=policy.issuer,
            leeway=policy.leeway,
            options={
                "verify_signature": True,
                "verify_exp": True,
                "verify_nbf": True,
                "verify_aud": policy.audience is not None,
                "verify_iss": policy.issuer is not None,
                "require": ["exp"],
            },
        )
    except ExpiredSignatureError as exc:
        raise ValueError("JWT has expired") from exc
    except InvalidTokenError as exc:
        raise ValueError("JWT signature verification failed") from exc
    except PyJWTError as exc:
        raise ValueError(f"JWT verification failed: {exc}") from exc


def _enforce_expiry(payload: dict[str, Any], leeway: int) -> None:
    exp = payload.get("exp")
    if exp is None:
        raise ValueError("JWT is missing required exp claim")
    if int(exp) < int(time.time()) - leeway:
        raise ValueError("JWT has expired")


def verify_jwt_token(
    token: str,
    *,
    secret: str | bytes | None = None,
    jwks_url: str | None = None,
    keys_by_kid: Mapping[str, str | bytes] | None = None,
    algorithms: tuple[str, ...] | None = None,
    audience: str | list[str] | None = None,
    issuer: str | None = None,
    leeway: int = 0,
) -> dict[str, Any]:
    """Verify a JWT token (variant 8): header parse, key resolve, signature verify, expiry check."""
    if not token or not isinstance(token, str):
        raise ValueError("token must be a non-empty string")

    policy = JwtVerificationPolicy(
        secret=secret,
        jwks_url=jwks_url,
        keys_by_kid=keys_by_kid,
        algorithms=algorithms or JwtVerificationPolicy().algorithms,
        audience=audience,
        issuer=issuer,
        leeway=leeway,
    )

    raw = _strip_bearer(token)
    header = _parse_header(raw)
    signing_key = _resolve_signing_key(raw, header, policy)
    payload = _verify_signature_and_claims(raw, signing_key, header["alg"], policy)
    _enforce_expiry(payload, policy.leeway)
    return payload
