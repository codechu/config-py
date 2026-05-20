"""TOML round-trip — skipped if ``tomli_w`` is not installed."""

from __future__ import annotations

import pytest

from codechu_config import Config, Field, Schema
from codechu_config._io import has_toml_writer

pytestmark = pytest.mark.skipif(
    not has_toml_writer(), reason="tomli_w not installed; TOML write skipped"
)


def test_toml_roundtrip(tmp_path):
    schema = Schema({
        "language": Field(str, default="en"),
        "watchdog.threshold": Field(int, default=90),
        "watchdog.enabled": Field(bool, default=True),
    })
    path = tmp_path / "cfg.toml"
    cfg = Config(schema, path, format="toml")
    cfg.set("language", "tr")
    cfg.set("watchdog.threshold", 75)
    cfg.save()

    fresh = Config(schema, path, format="toml").load()
    assert fresh.get("language") == "tr"
    assert fresh.get("watchdog.threshold") == 75
    assert fresh.get("watchdog.enabled") is True
