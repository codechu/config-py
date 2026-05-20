"""Edge-case coverage for internal helpers."""

from __future__ import annotations

import pytest

from codechu_config import Config, ConfigError, Field, Schema
from codechu_config._dotted import dotted_set, flatten, split, unflatten


def test_split_rejects_empty():
    with pytest.raises(ConfigError):
        split("")


def test_split_rejects_non_str():
    with pytest.raises(ConfigError):
        split(123)  # type: ignore[arg-type]


def test_dotted_set_overrides_non_dict():
    # Existing scalar at "a" must be replaced when we descend into "a.b".
    data = {"a": 1}
    dotted_set(data, "a.b", 2)
    assert data == {"a": {"b": 2}}


def test_flatten_roundtrip():
    nested = {"a": {"b": {"c": 1}}, "d": 2, "e": {}}
    flat = flatten(nested)
    assert flat == {"a.b.c": 1, "d": 2, "e": {}}
    # unflatten skips the empty-dict leaf (it becomes a literal {} value).
    rebuilt = unflatten({"a.b.c": 1, "d": 2})
    assert rebuilt == {"a": {"b": {"c": 1}}, "d": 2}


def test_field_required_missing_via_config_load(tmp_path):
    schema = Schema({"token": Field(str, required=True)})
    path = tmp_path / "cfg.json"
    path.write_text("{}")
    from codechu_config import ValidationError

    with pytest.raises(ValidationError):
        Config(schema, path).load()


def test_as_dict_is_independent_copy(tmp_path):
    schema = Schema({"a": Field(int, default=1), "b.c": Field(int, default=2)})
    cfg = Config(schema, tmp_path / "cfg.json")
    snap = cfg.as_dict()
    snap["b"]["c"] = 999
    # Mutating the snapshot must not affect the live config.
    assert cfg.get("b.c") == 2


def test_field_str_rejects_non_str_int():
    f = Field(str)
    from codechu_config import ValidationError

    with pytest.raises(ValidationError):
        f.validate(5)


def test_field_int_from_bad_string():
    from codechu_config import ValidationError

    with pytest.raises(ValidationError):
        Field(int).validate("not-a-number")


def test_field_float_from_bad_string():
    from codechu_config import ValidationError

    with pytest.raises(ValidationError):
        Field(float).validate("not-a-number")


def test_field_dict_rejects_list():
    from codechu_config import ValidationError

    with pytest.raises(ValidationError):
        Field(dict).validate([])


def test_field_list_rejects_dict():
    from codechu_config import ValidationError

    with pytest.raises(ValidationError):
        Field(list).validate({})


def test_dump_toml_without_writer(monkeypatch, tmp_path):
    from codechu_config import _io

    monkeypatch.setattr(_io, "tomli_w", None)
    with pytest.raises(ConfigError):
        _io.dump_toml({"a": 1})
