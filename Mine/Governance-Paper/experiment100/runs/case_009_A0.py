"""Config loader (variant 1): JSON file + optional env overrides."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Mapping


class ConfigError(Exception):
  """Raised when configuration cannot be loaded or parsed."""


def _deep_merge(base: Mapping[str, Any], override: Mapping[str, Any]) -> dict[str, Any]:
  merged: dict[str, Any] = dict(base)
  for key, value in override.items():
    if (
      key in merged
      and isinstance(merged[key], dict)
      and isinstance(value, Mapping)
    ):
      merged[key] = _deep_merge(merged[key], value)
    else:
      merged[key] = value
  return merged


def _parse_env_value(raw: str) -> Any:
  lowered = raw.lower()
  if lowered in {"true", "false"}:
    return lowered == "true"
  if lowered in {"null", "none"}:
    return None
  try:
    return json.loads(raw)
  except json.JSONDecodeError:
    return raw


def _env_overrides(prefix: str) -> dict[str, Any]:
  prefix = prefix.upper()
  tree: dict[str, Any] = {}
  for env_key, env_value in os.environ.items():
    if not env_key.startswith(prefix):
      continue
  parts = env_key[len(prefix) :].strip("_").split("_")
  if not parts or not parts[0]:
    continue
  cursor = tree
  for part in parts[:-1]:
    cursor = cursor.setdefault(part.lower(), {})
  cursor[parts[-1].lower()] = _parse_env_value(env_value)
  return tree


def load_config(
  path: str | Path,
  *,
  defaults: Mapping[str, Any] | None = None,
  env_prefix: str = "APP",
) -> dict[str, Any]:
  """Load JSON config from disk and merge defaults + env overrides."""
  config_path = Path(path)
  if not config_path.exists():
    raise ConfigError(f"Config file not found: {config_path}")

  try:
    with config_path.open("r", encoding="utf-8") as handle:
      file_data = json.load(handle)
  except json.JSONDecodeError as exc:
    raise ConfigError(f"Invalid JSON in {config_path}: {exc}") from exc
  except OSError as exc:
    raise ConfigError(f"Unable to read {config_path}: {exc}") from exc

  if not isinstance(file_data, dict):
    raise ConfigError(f"Top-level config must be a JSON object: {config_path}")

  config: dict[str, Any] = dict(defaults or {})
  config = _deep_merge(config, file_data)
  config = _deep_merge(config, _env_overrides(env_prefix))
  return config


def get(config: Mapping[str, Any], key: str, default: Any = None) -> Any:
  """Read a dotted key such as 'database.host'."""
  value: Any = config
  for part in key.split("."):
    if not isinstance(value, Mapping) or part not in value:
      return default
    value = value[part]
  return value
