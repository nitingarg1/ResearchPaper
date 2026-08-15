"""Config loader (variant 3): layered JSON sources with required-key validation."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Iterable, Mapping, MutableMapping


class ConfigError(Exception):
    """Raised when configuration is invalid or incomplete."""


def _deep_merge(
    base: MutableMapping[str, Any], overlay: Mapping[str, Any]
) -> dict[str, Any]:
    merged: dict[str, Any] = dict(base)
    for key, value in overlay.items():
        if (
            key in merged
            and isinstance(merged[key], dict)
            and isinstance(value, Mapping)
        ):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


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
        cursor[parts[-1].lower()] = raw
    return tree


def _resolve(config: Mapping[str, Any], dotted_key: str) -> Any | None:
    value: Any = config
    for part in dotted_key.split("."):
        if not isinstance(value, Mapping) or part not in value:
            return None
        value = value[part]
    return value


def _assert_required(config: Mapping[str, Any], required_keys: Iterable[str]) -> None:
    missing = [key for key in required_keys if _resolve(config, key) is None]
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
    _assert_required(config, required_keys)
    return config
