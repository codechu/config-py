"""Atomic save must leave the original file intact on failure."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from codechu_config import Config, Field, Schema


@pytest.fixture
def schema():
    return Schema({"language": Field(str, default="en")})


def test_no_temp_files_after_save(tmp_path, schema):
    path = tmp_path / "cfg.json"
    cfg = Config(schema, path)
    cfg.set("language", "tr")
    cfg.save()

    leftover = [p.name for p in tmp_path.iterdir() if p.name.startswith(".cfg.json.")]
    assert leftover == [], f"temp files leaked: {leftover}"


def test_save_interruption_preserves_original(tmp_path, schema):
    """If os.replace fails mid-save, the original file content survives."""
    path = tmp_path / "cfg.json"
    cfg = Config(schema, path)
    cfg.set("language", "en")
    cfg.save()
    original = path.read_bytes()

    # Now try to save a new value, but simulate failure at the replace step.
    cfg.set("language", "tr")

    def boom(src, dst):
        raise OSError("simulated crash before atomic rename")

    with patch("codechu_config._io.os.replace", side_effect=boom):
        with pytest.raises(OSError):
            cfg.save()

    # Original content must still be on disk, byte-identical.
    assert path.read_bytes() == original
    # And no temp file should be left behind.
    leftover = [p.name for p in tmp_path.iterdir() if p.name.startswith(".cfg.json.")]
    assert leftover == [], f"temp files leaked: {leftover}"


def test_creates_parent_dirs(tmp_path, schema):
    path = tmp_path / "nested" / "dir" / "cfg.json"
    cfg = Config(schema, path)
    cfg.save()
    assert path.exists()
