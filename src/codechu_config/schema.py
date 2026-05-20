"""Collection of fields keyed by dotted name."""

from __future__ import annotations

from typing import Any, Mapping

from . import _dotted
from ._exceptions import ValidationError
from .field import Field


class Schema:
    """A schema is a mapping of dotted key -> :class:`Field`.

    Example
    -------
    >>> Schema({
    ...     "language": Field(str, default="en", choices=["en", "tr"]),
    ...     "watchdog.threshold": Field(int, default=90, range=(0, 100)),
    ... })
    """

    def __init__(self, fields: Mapping[str, Field]) -> None:
        if not isinstance(fields, Mapping):
            raise TypeError("Schema expects a mapping of name -> Field")
        for k, v in fields.items():
            if not isinstance(k, str) or not k:
                raise ValueError(f"invalid schema key: {k!r}")
            if not isinstance(v, Field):
                raise TypeError(f"{k}: expected Field, got {type(v).__name__}")
        # Preserve insertion order for deterministic defaults().
        self._fields: dict[str, Field] = dict(fields)

    # ------------------------------------------------------------------
    # introspection
    # ------------------------------------------------------------------
    def __contains__(self, key: str) -> bool:
        return key in self._fields

    def __iter__(self):
        return iter(self._fields)

    def __len__(self) -> int:
        return len(self._fields)

    def fields(self) -> dict[str, Field]:
        return dict(self._fields)

    def field(self, key: str) -> Field | None:
        return self._fields.get(key)

    # ------------------------------------------------------------------
    # operations
    # ------------------------------------------------------------------
    def defaults(self) -> dict[str, Any]:
        """Return a fresh nested dict with all field defaults populated."""
        out: dict[str, Any] = {}
        for key, field in self._fields.items():
            if field.required and field.default is None:
                # Required-without-default: omit; validate() will catch.
                continue
            _dotted.dotted_set(out, key, field.default)
        return out

    def validate(self, data: Mapping[str, Any]) -> dict[str, Any]:
        """Return a *new* dict with all known fields coerced + validated.

        Unknown keys are preserved as-is (forward-compatibility), but
        known keys are always coerced. Missing ``required`` fields with
        no default raise :class:`ValidationError`.
        """
        if not isinstance(data, Mapping):
            raise ValidationError(f"top-level config must be a dict, got {type(data).__name__}")
        # Start from a deep-ish copy of input so we don't mutate caller's dict.
        out = _clone(data)
        for key, field in self._fields.items():
            if _dotted.dotted_has(out, key):
                value = _dotted.dotted_get(out, key)
                _dotted.dotted_set(out, key, field.validate(value, key=key))
            else:
                if field.required and field.default is None:
                    raise ValidationError(f"{key}: required field missing")
                if field.default is not None or not field.required:
                    _dotted.dotted_set(out, key, field.default)
        return out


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
