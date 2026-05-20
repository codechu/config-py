"""Schema field descriptor with type/choices/range/required validation."""

from __future__ import annotations

from typing import Any, Iterable

from ._exceptions import ValidationError

# Sentinel used to distinguish "no default supplied" from "default is None".
_UNSET = object()


class Field:
    """Single schema element.

    Parameters
    ----------
    type:
        Python type the value must coerce to. Supported: ``str``, ``int``,
        ``float``, ``bool``, ``list``, ``dict``. ``None`` (the default)
        means "any type accepted".
    default:
        Default value used when the key is missing on load. Ignored if
        ``required=True`` and the value is absent.
    choices:
        Iterable of allowed values. The post-coercion value must be in
        this iterable, otherwise ``ValidationError``.
    range:
        ``(low, high)`` inclusive numeric range. Only applies to ``int``
        / ``float`` fields.
    required:
        If ``True`` and the key is missing from the loaded data, raise
        ``ValidationError``. Defaults to ``False``.
    doc:
        Human-readable description, surfaced by ``Schema.describe()``.
    """

    __slots__ = ("type", "default", "choices", "range", "required", "doc")

    def __init__(
        self,
        type: type | None = None,  # noqa: A002 — public API mirrors stdlib `type=`
        default: Any = _UNSET,
        choices: Iterable[Any] | None = None,
        range: tuple[float, float] | None = None,  # noqa: A002
        required: bool = False,
        doc: str = "",
    ) -> None:
        self.type = type
        self.default = None if default is _UNSET else default
        self.choices = tuple(choices) if choices is not None else None
        self.range = range
        self.required = required
        self.doc = doc

    # ------------------------------------------------------------------
    # public helpers
    # ------------------------------------------------------------------
    def has_default(self) -> bool:
        return self.default is not None or not self.required

    def validate(self, value: Any, *, key: str = "<field>") -> Any:
        """Coerce + validate ``value``; return the coerced value."""
        coerced = self._coerce(value, key)
        if self.choices is not None and coerced not in self.choices:
            raise ValidationError(
                f"{key}: {coerced!r} not in choices {list(self.choices)!r}"
            )
        if self.range is not None and isinstance(coerced, (int, float)) and not isinstance(
            coerced, bool
        ):
            low, high = self.range
            if coerced < low or coerced > high:
                raise ValidationError(
                    f"{key}: {coerced!r} outside range [{low}, {high}]"
                )
        return coerced

    # ------------------------------------------------------------------
    # internals
    # ------------------------------------------------------------------
    def _coerce(self, value: Any, key: str) -> Any:
        if self.type is None:
            return value
        t = self.type
        # bool must be checked *before* int (bool is a subclass of int).
        if t is bool:
            if isinstance(value, bool):
                return value
            if isinstance(value, str):
                low = value.strip().lower()
                if low in {"true", "1", "yes", "on"}:
                    return True
                if low in {"false", "0", "no", "off"}:
                    return False
            raise ValidationError(f"{key}: expected bool, got {value!r}")
        if t is int:
            if isinstance(value, bool):
                # Reject bool-as-int silent coercion (common footgun).
                raise ValidationError(f"{key}: expected int, got bool {value!r}")
            if isinstance(value, int):
                return value
            if isinstance(value, (str, float)):
                try:
                    return int(value)
                except (TypeError, ValueError) as exc:
                    raise ValidationError(f"{key}: cannot coerce {value!r} to int") from exc
            raise ValidationError(f"{key}: expected int, got {type(value).__name__}")
        if t is float:
            if isinstance(value, bool):
                raise ValidationError(f"{key}: expected float, got bool {value!r}")
            if isinstance(value, (int, float)):
                return float(value)
            if isinstance(value, str):
                try:
                    return float(value)
                except ValueError as exc:
                    raise ValidationError(f"{key}: cannot coerce {value!r} to float") from exc
            raise ValidationError(f"{key}: expected float, got {type(value).__name__}")
        if t is str:
            if isinstance(value, str):
                return value
            raise ValidationError(f"{key}: expected str, got {type(value).__name__}")
        if t is list:
            if isinstance(value, list):
                return value
            if isinstance(value, tuple):
                return list(value)
            raise ValidationError(f"{key}: expected list, got {type(value).__name__}")
        if t is dict:
            if isinstance(value, dict):
                return value
            raise ValidationError(f"{key}: expected dict, got {type(value).__name__}")
        # Fall-through for any other type — instance check only.
        if isinstance(value, t):
            return value
        raise ValidationError(f"{key}: expected {t.__name__}, got {type(value).__name__}")
