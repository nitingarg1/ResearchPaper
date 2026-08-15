"""Config loader (variant 3): layered JSON sources, env overrides, and dotted-key access."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any, Iterable, Mapping, MutableMapping

_ENV_PATTERN = re.compile(r"\$\{([A-Z0-9_]+)(?::([^}]*))?\}")


class ConfigError(Exception):
    """Raised when configuration cannot be loaded or parsed."""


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


def _load_json_file(path: Path) -> dict[str, Any]:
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


def _load_env_tree(prefix: str) -> dict[str, Any]:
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


def _resolve_path(config: Mapping[str, Any], dotted_key: str) -> Any:
    value: Any = config
    for part in dotted_key.split("."):
        if not isinstance(value, Mapping) or part not in value:
            return None
        value = value[part]
    return value


def load_config(
    *paths: str | Path,
    defaults: Mapping[str, Any] | None = None,
    env_prefix: str = "APP",
) -> dict[str, Any]:
    """Merge defaults, JSON files (in order), and prefixed environment variables."""
    config: dict[str, Any] = dict(defaults or {})
    for source in paths:
        config = _deep_merge(config, _load_json_file(Path(source)))
    config = _deep_merge(config, _load_env_tree(env_prefix))
    return _substitute_env(config)


def get(config: Mapping[str, Any], dotted_key: str, default: Any = None) -> Any:
    """Read a dotted key such as 'database.host'."""
    value = _resolve_path(config, dotted_key)
    return default if value is None and dotted_key.split(".")[-1] not in _leaf_exists(config, dotted_key) else value


def _leaf_exists(config: Mapping[str, Any], dotted_key: str) -> set[str]:
  """Return the final segment if the dotted path exists, else empty set."""
  value: Any = config
  parts = dotted_key.split(".")
  for part in parts[:-1]:
      if not isinstance(value, Mapping) or part not in value:
          return set()
      value = value[part]
  if isinstance(value, Mapping) and parts[-1] in value:
      return {parts[-1]}
  return set()


def require_keys(config: Mapping[str, Any], keys: Iterable[str]) -> None:
    """Raise ConfigError if any dotted required key is missing or null."""
    missing: list[str] = []
    for key in keys:
        value = _resolve_path(config, key)
        if value is None:
            missing.append(key)
    if missing:
        label = "keys" if len(missing) > 1 else "key"
        raise ConfigError(f"missing required config {label}: {', '.join(missing)}")
