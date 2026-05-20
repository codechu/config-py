"""End-to-end Config tests on the JSON backend."""

from __future__ import annotations

import json

import pytest

from codechu_config import Config, ConfigError, Field, Schema, ValidationError


@pytest.fixture
def schema():
    return Schema({
        "language": Field(str, default="en", choices=["en", "tr"]),
        "watchdog.threshold": Field(int, default=90, range=(0, 100)),
        "watchdog.enabled": Field(bool, default=True),
        "paths": Field(list, default=[]),
    })


def test_defaults_when_no_file(tmp_path, schema):
    cfg = Config(schema, tmp_path / "missing.json").load()
    assert cfg.get("language") == "en"
    assert cfg.get("watchdog.threshold") == 90


def test_save_then_load_roundtrip(tmp_path, schema):
    path = tmp_path / "cfg.json"
    cfg = Config(schema, path)
    cfg.set("language", "tr")
    cfg.set("watchdog.threshold", 75)
    cfg.save()

    fresh = Config(schema, path).load()
    assert fresh.get("language") == "tr"
    assert fresh.get("watchdog.threshold") == 75


def test_dotted_get_set(tmp_path, schema):
    cfg = Config(schema, tmp_path / "cfg.json")
    cfg.set("watchdog.threshold", 55)
    assert cfg.get("watchdog.threshold") == 55
    # dict sugar
    cfg["language"] = "tr"
    assert cfg["language"] == "tr"


def test_set_validates(tmp_path, schema):
    cfg = Config(schema, tmp_path / "cfg.json")
    with pytest.raises(ValidationError):
        cfg.set("language", "de")
    with pytest.raises(ValidationError):
        cfg.set("watchdog.threshold", 200)


def test_update_all_or_nothing(tmp_path, schema):
    cfg = Config(schema, tmp_path / "cfg.json")
    cfg.set("language", "en")
    with pytest.raises(ValidationError):
        cfg.update({"language": "tr", "watchdog.threshold": 999})
    # Original value must survive the failed bulk update.
    assert cfg.get("language") == "en"


def test_update_success(tmp_path, schema):
    cfg = Config(schema, tmp_path / "cfg.json")
    cfg.update({"language": "tr", "watchdog.threshold": 80})
    assert cfg.get("language") == "tr"
    assert cfg.get("watchdog.threshold") == 80


def test_load_invalid_json(tmp_path, schema):
    path = tmp_path / "cfg.json"
    path.write_text("{not valid json")
    with pytest.raises(ConfigError):
        Config(schema, path).load()


def test_load_validates(tmp_path, schema):
    path = tmp_path / "cfg.json"
    path.write_text(json.dumps({"language": "klingon"}))
    with pytest.raises(ValidationError):
        Config(schema, path).load()


def test_contains(tmp_path, schema):
    cfg = Config(schema, tmp_path / "cfg.json")
    assert "language" in cfg
    assert "watchdog.threshold" in cfg
    assert "nope" not in cfg


def test_getitem_keyerror_for_unknown(tmp_path, schema):
    cfg = Config(schema, tmp_path / "cfg.json")
    with pytest.raises(KeyError):
        _ = cfg["unknown_key"]


def test_unknown_format_rejected(tmp_path, schema):
    with pytest.raises(ConfigError):
        Config(schema, tmp_path / "cfg.yaml", format="yaml")
