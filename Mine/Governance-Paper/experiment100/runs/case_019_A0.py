"""Config loader (variant 2): layered sources with env substitution."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any, Iterable, Mapping, MutableMapping

_ENV_PATTERN = re.compile(r"\$\{([A-Z0-9_]+)(?::([^}]*))?\}")


class ConfigError(Exception):
    """Raised when configuration cannot be loaded or parsed."""


def _coerce(value: Any) -> Any:
    if not isinstance(value, str):
        return value
    lowered = value.lower()
    if lowered in {"true", "false"}:
        return lowered == "true"
    if lowered in {"null", "none"}:
        return None
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return value


def _substitute_env(value: Any) -> Any:
    if isinstance(value, str):
        def repl(match: re.Match[str]) -> str:
            name, default = match.group(1), match.group(2)
            return os.environ.get(name, default if default is not None else match.group(0))

        return _ENV_PATTERN.sub(repl, value)
    if isinstance(value, list):
        return [_substitute_env(item) for item in value]
    if isinstance(value, dict):
        return {key: _substitute_env(item) for key, item in value.items()}
    return value


def _deep_merge(base: MutableMapping[str, Any], overlay: Mapping[str, Any]) -> dict[str, Any]:
    merged: dict[str, Any] = dict(base)
    for key, value in overlay.items():
        if key in merged and isinstance(merged[key], dict) and isinstance(value, Mapping):
            merged[key] = _deep_merge(merged[key], value)
        else if key not in merged or not (
            isinstance(merged.get(key), dict) and isinstance(value, Mapping)
        ):
            merged[key] = value
    return merged


def _load_file(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise ConfigError(f"Config file not found: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ConfigError(f"Invalid JSON in {path}: {exc}") from exc
    except OSError as exc:
        raise ConfigError(f"Unable to read {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ConfigError(f"Top-level config must be a JSON object: {path}")
    return data


def _load_env(prefix: str = "APP") -> dict[str, Any]:
    prefix = prefix.upper()
    tree: dict[str, Any] = {}
    for env_key, raw_value in os.environ.items():
        if not env_key.startswith(prefix):
            continue
        parts = env_key[len(prefix) :].strip("_").split("_")
        if not parts or not parts[0]:
            continue
        cursor = tree
        for part in parts[:-1]:
            cursor = cursor.setdefault(part.lower(), {})
        cursor[parts[-1].lower()] = _coerce(raw_value)
    return tree


def load_config(
    *paths: str | Path,
    defaults: Mapping[str, Any] | None = None,
    env_prefix: str = "APP",
) -> dict[str, Any]:
    """Merge defaults, JSON files (in order), and env vars; expand ${VAR} placeholders."""
    config: dict[str, Any] = dict(defaults or {})
    for source in paths:
        config = _deep_merge(config, _load_file(Path(source)))
    config = _deep_merge(config, _load_env(env_prefix))
    return _substitute_env(config)


def get(config: Mapping[str, Any], dotted_key: str, default: Any = None) -> Any:
    """Read a dotted key such as 'database.host'."""
    value: Any = config
    for part in dotted_key.split("."):
        if not isinstance(value, Mapping) or part not in value:
            return default
        value = value[part]
    return value


def require(config: Mapping[str, Any], keys: Iterable[str]) -> None:
    """Raise ConfigError if any top-level required key is missing."""
    missing = [key for key in keys if key not in config]
    if missing:
        label = "keys" if len(missing) > 1 else "key"
        raise ConfigError(f"Missing required config {label}: {', '.join(missing)}")
