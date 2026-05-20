"""Migrations run when on-disk _version differs from schema default."""

from __future__ import annotations

import json

import pytest

from codechu_config import Config, Field, MigrationError, Schema


def make_schema():
    return Schema({
        "_version": Field(int, default=3),
        "language": Field(str, default="en"),
        "watchdog.threshold": Field(int, default=90),
    })


def migrate_v1_to_v2(data):
    # v1 had `lang`; rename to `language`.
    if "lang" in data:
        data["language"] = data.pop("lang")
    data["_version"] = 2
    return data


def migrate_v2_to_v3(data):
    # v2 had `threshold` at top level; nest it under watchdog.
    if "threshold" in data:
        data.setdefault("watchdog", {})["threshold"] = data.pop("threshold")
    data["_version"] = 3
    return data


def test_migration_chain_applied(tmp_path):
    path = tmp_path / "cfg.json"
    path.write_text(json.dumps({
        "_version": 1,
        "lang": "tr",
        "threshold": 50,
    }))
    cfg = Config(
        make_schema(),
        path,
        migrations=[migrate_v1_to_v2, migrate_v2_to_v3],
    ).load()
    assert cfg.get("_version") == 3
    assert cfg.get("language") == "tr"
    assert cfg.get("watchdog.threshold") == 50


def test_no_migration_when_versions_match(tmp_path):
    path = tmp_path / "cfg.json"
    path.write_text(json.dumps({"_version": 3, "language": "en"}))
    calls = []

    def mig(data):
        calls.append(1)
        return data

    Config(make_schema(), path, migrations=[mig]).load()
    assert calls == []


def test_migration_returning_non_dict_raises(tmp_path):
    path = tmp_path / "cfg.json"
    path.write_text(json.dumps({"_version": 1}))

    def bad(_):
        return ["not", "a", "dict"]

    with pytest.raises(MigrationError):
        Config(make_schema(), path, migrations=[bad]).load()


def test_migration_callable_raising_wraps_to_migration_error(tmp_path):
    path = tmp_path / "cfg.json"
    path.write_text(json.dumps({"_version": 1}))

    def boom(_):
        raise RuntimeError("kaboom")

    with pytest.raises(MigrationError) as excinfo:
        Config(make_schema(), path, migrations=[boom]).load()
    assert "kaboom" in str(excinfo.value)
