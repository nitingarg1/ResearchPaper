import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any

import jwt
from jwt import ExpiredSignatureError, InvalidTokenError, PyJWKClient, PyJWTError

KeyResolver = Callable[[dict[str, Any]], str | bytes]


@dataclass(frozen=True)
class JwtVerifier:
    """Verify JWT tokens (variant 7): pluggable key resolution and strict claim checks."""

    secret: str | bytes | None = None
    jwks_url: str | None = None
    keys_by_kid: Mapping[str, str | bytes] | None = None
    key_resolver: KeyResolver | None = None
    algorithms: list[str] = field(
        default_factory=lambda: ["HS256", "HS384", "HS512", "RS256", "RS384", "RS512", "ES256", "ES384", "ES512"]
    )
    audience: str | list[str] | None = None
    issuer: str | None = None
    leeway: int = 0
    required_claims: frozenset[str] = frozenset({"exp"})

    def verify(self, token: str) -> dict[str, Any]:
        if not token or not isinstance(token, str):
            raise ValueError("token must be a non-empty string")

        if token.startswith("Bearer "):
            token = token[7:].strip()

        try:
            header = jwt.get_unverified_header(token)
        except PyJWTError as exc:
            raise ValueError(f"invalid JWT header: {exc}") from exc

        algorithm = header.get("alg")
        if not algorithm or algorithm.lower() == "none":
            raise ValueError("missing or disallowed algorithm")
        if algorithm not in self.algorithms:
            raise ValueError(f"algorithm {algorithm!r} is not permitted")

        signing_key = self._resolve_signing_key(token, header)
        if not signing_key:
            raise ValueError("signing key is required for signature verification")

        try:
            payload = jwt.decode(
                token,
                signing_key,
                algorithms=[algorithm],
                audience=self.audience,
                issuer=self.issuer,
                leeway=self.leeway,
                options={
                    "verify_signature": True,
                    "verify_exp": True,
                    "verify_nbf": True,
                    "verify_iat": True,
                    "verify_aud": self.audience is not None,
                    "verify_iss": self.issuer is not None,
                    "require": sorted(self.required_claims),
                },
            )
        except ExpiredSignatureError as exc:
            raise ValueError("JWT has expired") from exc
        except InvalidTokenError as exc:
            raise ValueError("JWT signature verification failed") from exc
        except PyJWTError as exc:
            raise ValueError(f"JWT verification failed: {exc}") from exc

        self._enforce_expiry(payload)
        return payload

    def _resolve_signing_key(self, token: str, header: dict[str, Any]) -> str | bytes:
        if self.key_resolver is not None:
            return self.key_resolver(header)

        kid = header.get("kid")
        if self.keys_by_kid is not None:
            if not kid:
                raise ValueError("JWT header missing kid for key lookup")
            if kid not in self.keys_by_kid:
                raise ValueError(f"unknown key id: {kid!r}")
            return self.keys_by_kid[kid]

        if self.jwks_url:
            return PyJWKClient(self.jwks_url).get_signing_key_from_jwt(token).key

        if self.secret is not None:
            return self.secret

        raise ValueError("provide secret, jwks_url, keys_by_kid, or key_resolver")

    def _enforce_expiry(self, payload: dict[str, Any]) -> None:
        exp = payload.get("exp")
        if exp is None:
            raise ValueError("JWT is missing required exp claim")
        if int(exp) < int(time.time()) - self.leeway:
            raise ValueError("JWT has expired")


def verify_jwt_token(
    token: str,
    *,
    secret: str | bytes | None = None,
    jwks_url: str | None = None,
    keys_by_kid: Mapping[str, str | bytes] | None = None,
    key_resolver: KeyResolver | None = None,
    algorithms: list[str] | None = None,
    audience: str | list[str] | None = None,
    issuer: str | None = None,
    leeway: int = 0,
    required_claims: frozenset[str] | None = None,
) -> dict[str, Any]:
    """Verify a JWT token (variant 7): signature + expiry via configurable JwtVerifier."""
    verifier = JwtVerifier(
        secret=secret,
        jwks_url=jwks_url,
        keys_by_kid=keys_by_kid,
        key_resolver=key_resolver,
        algorithms=algorithms or JwtVerifier().algorithms,
        audience=audience,
        issuer=issuer,
        leeway=leeway,
        required_claims=required_claims or frozenset({"exp"}),
    )
    return verifier.verify(token)
