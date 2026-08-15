"""Config loader (variant 9): layered sources, multi-format files, .env, env substitution, profiles, includes, CLI overrides, and strict required-key validation."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, MutableMapping

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    tomllib = None  # type: ignore[assignment]

_ENV_PATTERN = re.compile(r"\$\{([A-Z0-9_]+)(?::([^}]*))?\}")
_MISSING = object()


class ConfigError(Exception):
    """Raised when configuration cannot be loaded or is incomplete."""


def _coerce(raw: str) -> Any:
    lowered = raw.lower()
    if lowered in {"true", "false"}:
        return lowered == "true"
    if lowered in {"null", "none"}:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw


def _deep_merge(base: MutableMapping[str, Any], overlay: Mapping[str, Any]) -> dict[str, Any]:
    merged: dict[str, Any] = dict(base)
    for key, value in overlay.items():
        if key in merged and isinstance(merged[key], dict) and isinstance(value, Mapping):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def _substitute_env(value: Any) -> Any:
    if isinstance(value, str):

        def repl(match: re.Match[str]) -> str:
            name, default = match.group(1), match.group(2)
            if name in os.environ:
                return os.environ[name]
            if default is not None:
                return default
            raise ConfigError(f"unset environment variable referenced in config: {name}")

        return _ENV_PATTERN.sub(repl, value)
    if isinstance(value, list):
        return [_substitute_env(item) for item in value]
    if isinstance(value, dict):
        return {key: _substitute_env(item) for key, item in value.items()}
    return value


def _read_file(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise ConfigError(f"config file not found: {path}")

    suffix = path.suffix.lower()
    try:
        text = path.read_text(encoding="utf-8")
        if suffix == ".json":
            data = json.loads(text)
        elif suffix in {".toml", ".tml"}:
            if tomllib is None:
                raise ConfigError(f"TOML support unavailable (Python 3.11+ required): {path}")
            data = tomllib.loads(text)
        else:
            try:
                data = json.loads(text)
            except json.JSONDecodeError:
                if tomllib is None:
                    raise ConfigError(f"unsupported config format: {path}") from None
                data = tomllib.loads(text)
    except json.JSONDecodeError as exc:
        raise ConfigError(f"invalid JSON in {path}: {exc}") from exc
    except Exception as exc:
        if isinstance(exc, ConfigError):
            raise
        raise ConfigError(f"unable to parse {path}: {exc}") from exc
    except OSError as exc:
        raise ConfigError(f"unable to read {path}: {exc}") from exc

    if not isinstance(data, dict):
        raise ConfigError(f"top-level config must be a mapping: {path}")
    return data


def _load_with_includes(path: Path, seen: set[Path] | None = None) -> dict[str, Any]:
    resolved = path.resolve()
    seen = seen or set()
    if resolved in seen:
        raise ConfigError(f"circular config include detected: {resolved}")
    seen.add(resolved)

    data = _read_file(resolved)
    includes = data.pop("include", ())
    if isinstance(includes, str):
        includes = (includes,)
    if not isinstance(includes, (list, tuple)):
        raise ConfigError(f"'include' must be a string or list in {resolved}")

    merged: dict[str, Any] = {}
    base_dir = resolved.parent
    for include in includes:
        merged = _deep_merge(merged, _load_with_includes(base_dir / str(include), seen))
    return _deep_merge(merged, data)


def _load_dotenv(path: Path, *, override: bool = False) -> None:
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("export "):
            stripped = stripped[7:].lstrip()
        if "=" not in stripped:
            continue
        key, raw = stripped.split("=", 1)
        key = key.strip()
        if not key:
            continue
        value = raw.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        if override or key not in os.environ:
            os.environ[key] = value


def _env_tree(prefix: str) -> dict[str, Any]:
    prefix = prefix.upper()
    tree: dict[str, Any] = {}
    for env_key, raw in os.environ.items():
        if not env_key.startswith(prefix):
            continue
        parts = env_key[len(prefix) :].strip("_").split("_")
        if not parts or not parts[0]:
            continue
        cursor = tree
        for part in parts[:-1]:
            cursor = cursor.setdefault(part.lower(), {})
        cursor[parts[-1].lower()] = _coerce(raw)
    return tree


def _cli_tree(args: Mapping[str, Any]) -> dict[str, Any]:
    tree: dict[str, Any] = {}
    for dotted_key, raw in args.items():
        cursor = tree
        parts = dotted_key.split(".")
        for part in parts[:-1]:
            cursor = cursor.setdefault(part, {})
        cursor[parts[-1]] = raw if not isinstance(raw, str) else _coerce(raw)
    return tree


def _resolve(config: Mapping[str, Any], dotted_key: str) -> Any:
    value: Any = config
    for part in dotted_key.split("."):
        if not isinstance(value, Mapping) or part not in value:
            return _MISSING
        value = value[part]
    return value


def _assert_required(
    config: Mapping[str, Any],
    required: Mapping[str, type | tuple[type, ...]] | Iterable[str],
) -> None:
    if isinstance(required, Mapping):
        missing: list[str] = []
        wrong_type: list[str] = []
        for key, expected in required.items():
            value = _resolve(config, key)
            if value is _MISSING or value is None:
                missing.append(key)
                continue
            types = expected if isinstance(expected, tuple) else (expected,)
            if not isinstance(value, types):
                names = ", ".join(t.__name__ for t in types)
                wrong_type.append(f"{key} (expected {names}, got {type(value).__name__})")
        if missing:
            label = "keys" if len(missing) > 1 else "key"
            raise ConfigError(f"missing required config {label}: {', '.join(missing)}")
        if wrong_type:
            raise ConfigError(f"invalid config types: {', '.join(wrong_type)}")
        return

    missing = [
        key
        for key in required
        if _resolve(config, key) is _MISSING or _resolve(config, key) is None
    ]
    if missing:
        label = "keys" if len(missing) > 1 else "key"
        raise ConfigError(f"missing required config {label}: {', '.join(missing)}")


def load_config(
    *sources: str | Path | Mapping[str, Any],
    defaults: Mapping[str, Any] | None = None,
    env_prefix: str = "APP",
    profile: str | None = None,
    profile_env: str = "APP_PROFILE",
    cli_overrides: Mapping[str, Any] | None = None,
    required: Mapping[str, type | tuple[type, ...]] | Iterable[str] = (),
    config_path_env: str = "CONFIG_PATH",
    local_filename: str = "config.local.json",
    dotenv_paths: Iterable[str | Path] = (".env", ".env.local"),
    dotenv_override: bool = False,
) -> dict[str, Any]:
    """Merge defaults, dotenv, JSON/TOML files, profile, local overlay, env vars, and CLI overrides."""
    for dotenv_path in dotenv_paths:
        _load_dotenv(Path(dotenv_path), override=dotenv_override)

    config: dict[str, Any] = dict(defaults or {})

    env_path = os.environ.get(config_path_env)
    if env_path:
        config = _deep_merge(config, _load_with_includes(Path(env_path)))

    for source in sources:
        if isinstance(source, Mapping):
            config = _deep_merge(config, source)
        else:
            config = _deep_merge(config, _load_with_includes(Path(source)))

    active_profile = profile or os.environ.get(profile_env)
    if active_profile:
        for candidate in (
            Path(f"config.{active_profile}.json"),
            Path(f"config.{active_profile}.toml"),
            Path(f"config/{active_profile}.json"),
            Path(f"config/{active_profile}.toml"),
        ):
            if candidate.is_file():
                config = _deep_merge(config, _load_with_includes(candidate))

    local_candidates = (
        Path(local_filename),
        Path(local_filename).with_suffix(".toml"),
    )
    for local_path in local_candidates:
        if local_path.is_file():
            config = _deep_merge(config, _load_with_includes(local_path))

    config = _deep_merge(config, _env_tree(env_prefix))
    if cli_overrides:
        config = _deep_merge(config, _cli_tree(cli_overrides))
    config = _substitute_env(config)
    _assert_required(config, required)
    return config


def get(config: Mapping[str, Any], dotted_key: str, default: Any = None) -> Any:
    """Read a dotted key such as 'database.host'."""
    value = _resolve(config, dotted_key)
    return default if value is _MISSING else value


def require(
    config: Mapping[str, Any],
    key: str,
    *,
    cast: Callable[[Any], Any] | None = None,
) -> Any:
    """Return a required dotted key, optionally cast; raise ConfigError if absent."""
    value = _resolve(config, key)
    if value is _MISSING or value is None:
        raise ConfigError(f"missing required config key: {key}")
    if cast is None:
        return value
    try:
        return cast(value)
    except (TypeError, ValueError) as exc:
        raise ConfigError(f"invalid value for config key {key}: {exc}") from exc


def require_keys(config: Mapping[str, Any], keys: Iterable[str]) -> None:
    """Raise ConfigError if any dotted required key is missing or null."""
    _assert_required(config, keys)
