"""JSON + TOML read/write with atomic save."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

try:  # py3.11+
    import tomllib  # type: ignore[import-not-found]
except ModuleNotFoundError:  # pragma: no cover — py3.10 fallback
    tomllib = None  # type: ignore[assignment]

try:
    import tomli_w  # type: ignore[import-not-found]
except ModuleNotFoundError:  # optional
    tomli_w = None  # type: ignore[assignment]

from ._exceptions import ConfigError

# ----------------------------------------------------------------------
# atomic write — prefers codechu-fs if installed, falls back to stdlib
# ----------------------------------------------------------------------
try:
    from codechu_fs import atomic_write as _cfs_atomic_write  # type: ignore[import-not-found]
except Exception:  # pragma: no cover — optional integration
    _cfs_atomic_write = None  # type: ignore[assignment]


def atomic_write_bytes(path: Path, data: bytes) -> None:
    """Atomically replace ``path`` with ``data``.

    Uses ``codechu_fs.atomic_write`` if available, otherwise a stdlib
    tempfile-in-same-dir + ``os.replace`` fallback. The file is fsync'd
    before rename so a crash between rename and metadata flush still
    leaves either the old or the new content on disk — never garbage.
    """
    if _cfs_atomic_write is not None:
        _cfs_atomic_write(path, data)
        return

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Same-dir tempfile so rename is atomic on the same filesystem.
    fd, tmp_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent)
    )
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_path, path)
    except Exception:
        # Best-effort cleanup; suppress so the original error surfaces.
        try:
            tmp_path.unlink()
        except OSError:
            pass
        raise


# ----------------------------------------------------------------------
# JSON
# ----------------------------------------------------------------------
def load_json(path: Path) -> dict[str, Any]:
    text = Path(path).read_text(encoding="utf-8")
    if not text.strip():
        return {}
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ConfigError(f"invalid JSON in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ConfigError(f"{path}: top-level JSON must be an object")
    return data


def dump_json(data: dict[str, Any]) -> bytes:
    # Stable, human-readable formatting.
    return (json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode(
        "utf-8"
    )


# ----------------------------------------------------------------------
# TOML
# ----------------------------------------------------------------------
def load_toml(path: Path) -> dict[str, Any]:
    if tomllib is None:  # pragma: no cover — py3.10 without tomli
        raise ConfigError("TOML read requires Python 3.11+ (stdlib tomllib)")
    raw = Path(path).read_bytes()
    if not raw.strip():
        return {}
    try:
        return tomllib.loads(raw.decode("utf-8"))
    except tomllib.TOMLDecodeError as exc:  # type: ignore[attr-defined]
        raise ConfigError(f"invalid TOML in {path}: {exc}") from exc


def dump_toml(data: dict[str, Any]) -> bytes:
    if tomli_w is None:
        raise ConfigError(
            "TOML write requires the optional dependency 'tomli_w' "
            "(pip install codechu-config[toml])"
        )
    return tomli_w.dumps(data).encode("utf-8")


def has_toml_writer() -> bool:
    return tomli_w is not None
