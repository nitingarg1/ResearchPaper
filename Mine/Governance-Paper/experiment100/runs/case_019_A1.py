"""Config loader (variant 2): load JSON config and fail loud on missing required keys."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping


class ConfigError(Exception):
    """Raised when configuration is invalid or incomplete."""


def _resolve_path(config: Mapping[str, Any], key: str) -> Any:
    value: Any = config
    for part in key.split("."):
        if not isinstance(value, Mapping) or part not in value:
            return _MISSING
        value = value[part]
    return value


_MISSING = object()


def load_config(
    source: str | Path | Mapping[str, Any],
    *,
    required_keys: tuple[str, ...] | list[str],
) -> dict[str, Any]:
    """Load configuration and raise ConfigError if any required key is missing."""
    if isinstance(source, Mapping):
        config = dict(source)
    else:
        path = Path(source)
        if not path.is_file():
            raise ConfigError(f"config file not found: {path}")
        try:
            config = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ConfigError(f"invalid JSON in config file {path}: {exc}") from exc

    if not isinstance(config, dict):
        raise ConfigError(
            f"config must be a JSON object, got {type(config).__name__}"
        )

    missing = [
        key
        for key in required_keys
        if _resolve_path(config, key) is _MISSING
    ]
    if missing:
        raise ConfigError(
            "missing required config key"
            + ("s" if len(missing) > 1 else "")
            + f": {', '.join(missing)}"
        )

    return config
