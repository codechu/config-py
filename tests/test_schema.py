"""Schema-level behaviour: defaults, validate, required-missing, dotted keys."""

from __future__ import annotations

import pytest

from codechu_config import Field, Schema, ValidationError


def test_defaults_nested():
    sch = Schema({
        "language": Field(str, default="en"),
        "watchdog.threshold": Field(int, default=90),
        "watchdog.enabled": Field(bool, default=True),
    })
    assert sch.defaults() == {
        "language": "en",
        "watchdog": {"threshold": 90, "enabled": True},
    }


def test_validate_coerces():
    sch = Schema({"port": Field(int, default=8080)})
    out = sch.validate({"port": "9000"})
    assert out["port"] == 9000


def test_validate_required_missing():
    sch = Schema({"token": Field(str, required=True)})
    with pytest.raises(ValidationError):
        sch.validate({})


def test_validate_required_present():
    sch = Schema({"token": Field(str, required=True)})
    out = sch.validate({"token": "abc"})
    assert out == {"token": "abc"}


def test_unknown_keys_preserved():
    sch = Schema({"language": Field(str, default="en")})
    out = sch.validate({"language": "tr", "future_feature": 42})
    assert out["future_feature"] == 42


def test_validate_fills_missing_with_defaults():
    sch = Schema({
        "a": Field(int, default=1),
        "b.c": Field(str, default="x"),
    })
    out = sch.validate({})
    assert out == {"a": 1, "b": {"c": "x"}}


def test_validate_rejects_non_mapping():
    sch = Schema({"a": Field(int, default=1)})
    with pytest.raises(ValidationError):
        sch.validate([])  # type: ignore[arg-type]


def test_schema_rejects_non_field_value():
    with pytest.raises(TypeError):
        Schema({"a": "not a field"})  # type: ignore[dict-item]


def test_schema_rejects_empty_key():
    with pytest.raises(ValueError):
        Schema({"": Field(int)})
