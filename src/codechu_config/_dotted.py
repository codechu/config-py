"""Dotted-key get/set/delete helpers on nested dicts."""

from __future__ import annotations

from typing import Any

from ._exceptions import ConfigError


def split(key: str) -> list[str]:
    if not isinstance(key, str) or not key:
        raise ConfigError(f"invalid key: {key!r}")
    return key.split(".")


def dotted_get(data: dict[str, Any], key: str, default: Any = None) -> Any:
    parts = split(key)
    cur: Any = data
    for p in parts:
        if not isinstance(cur, dict) or p not in cur:
            return default
        cur = cur[p]
    return cur


def dotted_set(data: dict[str, Any], key: str, value: Any) -> None:
    parts = split(key)
    cur: dict[str, Any] = data
    for p in parts[:-1]:
        nxt = cur.get(p)
        if not isinstance(nxt, dict):
            nxt = {}
            cur[p] = nxt
        cur = nxt
    cur[parts[-1]] = value


def dotted_has(data: dict[str, Any], key: str) -> bool:
    parts = split(key)
    cur: Any = data
    for p in parts:
        if not isinstance(cur, dict) or p not in cur:
            return False
        cur = cur[p]
    return True


def flatten(data: dict[str, Any], prefix: str = "") -> dict[str, Any]:
    """Flatten nested dict into ``{"a.b.c": value}`` form.

    Lists / scalars are emitted as leaf values; only dicts are recursed.
    """
    out: dict[str, Any] = {}
    for k, v in data.items():
        new_key = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict):
            nested = flatten(v, new_key)
            if nested:
                out.update(nested)
            else:
                out[new_key] = {}
        else:
            out[new_key] = v
    return out


def unflatten(flat: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in flat.items():
        dotted_set(out, k, v)
    return out
