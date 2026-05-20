"""Runtime config object — load/save, dotted access, migrations."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable, Iterable, Mapping

from . import _dotted, _io
from ._exceptions import ConfigError, MigrationError
from .schema import Schema

Migration = Callable[[dict[str, Any]], dict[str, Any]]

_FORMATS = ("json", "toml")


class Config:
    """Mutable, schema-validated configuration backed by a file.

    Parameters
    ----------
    schema:
        :class:`Schema` describing every known field.
    path:
        File path the config persists to.
    format:
        ``"json"`` (default) or ``"toml"``.
    migrations:
        Optional list of ``Callable[[dict], dict]`` applied in order
        when the on-disk ``_version`` differs from the schema's
        ``_version`` default. Each migration is responsible for bumping
        ``_version`` itself.
    """

    def __init__(
        self,
        schema: Schema,
        path: str | Path,
        *,
        format: str = "json",  # noqa: A002 — matches docstring
        migrations: Iterable[Migration] | None = None,
    ) -> None:
        if not isinstance(schema, Schema):
            raise TypeError("schema must be a Schema instance")
        if format not in _FORMATS:
            raise ConfigError(f"unknown format {format!r}; expected one of {_FORMATS}")
        self._schema = schema
        self._path = Path(path)
        self._format = format
        self._migrations: tuple[Migration, ...] = tuple(migrations or ())
        # Initial in-memory state = schema defaults (already validated).
        self._data: dict[str, Any] = schema.defaults()

    # ------------------------------------------------------------------
    # introspection
    # ------------------------------------------------------------------
    @property
    def path(self) -> Path:
        return self._path

    @property
    def format(self) -> str:
        return self._format

    @property
    def schema(self) -> Schema:
        return self._schema

    def as_dict(self) -> dict[str, Any]:
        """Return a shallow-ish copy of the current nested data."""
        return _clone(self._data)

    # ------------------------------------------------------------------
    # load / save
    # ------------------------------------------------------------------
    def load(self) -> "Config":
        """Read the file, run migrations if needed, validate against schema."""
        if not self._path.exists():
            # No file yet — keep defaults; nothing to do.
            self._data = self._schema.defaults()
            return self
        raw = _io.load_json(self._path) if self._format == "json" else _io.load_toml(self._path)
        migrated = self._migrate(raw)
        self._data = self._schema.validate(migrated)
        return self

    def save(self) -> "Config":
        """Atomically persist the current data to disk."""
        # Re-validate before writing — defends against direct ``_data`` mutation.
        validated = self._schema.validate(self._data)
        self._data = validated
        payload = (
            _io.dump_json(validated) if self._format == "json" else _io.dump_toml(validated)
        )
        _io.atomic_write_bytes(self._path, payload)
        return self

    # ------------------------------------------------------------------
    # dotted-key access
    # ------------------------------------------------------------------
    def get(self, key: str, default: Any = None) -> Any:
        if not _dotted.dotted_has(self._data, key):
            field = self._schema.field(key)
            if field is not None:
                return field.default
            return default
        return _dotted.dotted_get(self._data, key)

    def set(self, key: str, value: Any) -> None:  # noqa: A003 — public name
        field = self._schema.field(key)
        if field is not None:
            value = field.validate(value, key=key)
        _dotted.dotted_set(self._data, key, value)

    def update(self, updates: Mapping[str, Any]) -> None:
        """Bulk update — every key is validated before any is applied."""
        if not isinstance(updates, Mapping):
            raise TypeError("update() expects a mapping")
        # Validate against a candidate copy first; commit only if all pass.
        candidate = _clone(self._data)
        for key, value in updates.items():
            field = self._schema.field(key)
            coerced = field.validate(value, key=key) if field is not None else value
            _dotted.dotted_set(candidate, key, coerced)
        # Full schema sweep to catch cross-field issues / required misses.
        self._data = self._schema.validate(candidate)

    # ------------------------------------------------------------------
    # dict-like sugar
    # ------------------------------------------------------------------
    def __getitem__(self, key: str) -> Any:
        if not _dotted.dotted_has(self._data, key) and self._schema.field(key) is None:
            raise KeyError(key)
        return self.get(key)

    def __setitem__(self, key: str, value: Any) -> None:
        self.set(key, value)

    def __contains__(self, key: str) -> bool:
        return _dotted.dotted_has(self._data, key) or self._schema.field(key) is not None

    # ------------------------------------------------------------------
    # migrations
    # ------------------------------------------------------------------
    def _migrate(self, data: dict[str, Any]) -> dict[str, Any]:
        if not self._migrations:
            return data
        target = self._target_version()
        current = data.get("_version") if isinstance(data, dict) else None
        if current == target:
            return data
        out = data
        for mig in self._migrations:
            try:
                out = mig(out)
            except Exception as exc:
                raise MigrationError(
                    f"migration {getattr(mig, '__name__', mig)!r} failed: {exc}"
                ) from exc
            if not isinstance(out, dict):
                raise MigrationError(
                    f"migration {getattr(mig, '__name__', mig)!r} returned "
                    f"{type(out).__name__}, expected dict"
                )
            if out.get("_version") == target:
                break
        return out

    def _target_version(self) -> Any:
        field = self._schema.field("_version")
        return field.default if field is not None else None


def _clone(data: Mapping[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in data.items():
        if isinstance(v, dict):
            out[k] = _clone(v)
        elif isinstance(v, list):
            out[k] = list(v)
        else:
            out[k] = v
    return out
