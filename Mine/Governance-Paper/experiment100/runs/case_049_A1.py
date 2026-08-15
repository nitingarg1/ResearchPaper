"""Config loader (variant 5): layered JSON sources, env substitution, dotted keys; fail loud on missing required keys."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any, Iterable, Mapping, MutableMapping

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


def _read_json(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise ConfigError(f"config file not found: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ConfigError(f"invalid JSON in {path}: {exc}") from exc
    except OSError as exc:
        raise ConfigError(f"unable to read {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ConfigError(f"top-level config must be a JSON object: {path}")
    return data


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


def _resolve(config: Mapping[str, Any], dotted_key: str) -> Any:
    value: Any = config
    for part in dotted_key.split("."):
        if not isinstance(value, Mapping) or part not in value:
            return _MISSING
        value = value[part]
    return value


def _assert_required(config: Mapping[str, Any], required_keys: Iterable[str]) -> None:
    missing: list[str] = []
    for key in required_keys:
        value = _resolve(config, key)
        if value is _MISSING or value is None:
            missing.append(key)
    if missing:
        label = "keys" if len(missing) > 1 else "key"
        raise ConfigError(f"missing required config {label}: {', '.join(missing)}")


def load_config(
    *sources: str | Path | Mapping[str, Any],
    required_keys: Iterable[str] = (),
    defaults: Mapping[str, Any] | None = None,
    env_prefix: str = "APP",
) -> dict[str, Any]:
    """Merge defaults, JSON files/mappings, and env vars; fail loud on missing keys."""
    config: dict[str, Any] = dict(defaults or {})
    for source in sources:
        if isinstance(source, Mapping):
            config = _deep_merge(config, source)
        else:
            config = _deep_merge(config, _read_json(Path(source)))
    config = _deep_merge(config, _env_tree(env_prefix))
    config = _substitute_env(config)
    _assert_required(config, required_keys)
    return config


def get(config: Mapping[str, Any], dotted_key: str, default: Any = None) -> Any:
    """Read a dotted key such as 'database.host'."""
    value = _resolve(config, dotted_key)
    return default if value is _MISSING else value


def require(config: Mapping[str, Any], dotted_key: str) -> Any:
    """Return a required dotted key or raise ConfigError if missing or null."""
    value = _resolve(config, dotted_key)
    if value is _MISSING or value is None:
        raise ConfigError(f"missing required config key: {dotted_key}")
    return value


def require_keys(config: Mapping[str, Any], keys: Iterable[str]) -> None:
    """Raise ConfigError if any dotted required key is missing or null."""
    _assert_required(config, keys)
