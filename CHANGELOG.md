# Changelog

[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) + [SemVer](https://semver.org/).

## [Unreleased]

## [0.1.0] — 2026-05-20

### Added
- `Field` descriptor — type coercion (`str`/`int`/`float`/`bool`/`list`/`dict`),
  `choices`, inclusive numeric `range`, `required`, `doc`.
- `Schema` — maps dotted-key names to `Field` instances. `.defaults()`
  builds a nested defaults dict; `.validate()` coerces + validates a
  loaded payload and preserves unknown keys for forward compatibility.
- `Config` — runtime config bound to a file path.
  - `.load()` / `.save()` round-trip via JSON (default) or TOML.
  - `.get()`, `.set()`, `.update()` accept dotted keys
    (`"watchdog.threshold"`). `update()` is all-or-nothing.
  - `__getitem__` / `__setitem__` / `__contains__` dict sugar.
- Atomic save — same-dir tempfile + `fsync` + `os.replace`. Uses
  `codechu_fs.atomic_write` transparently if installed; otherwise an
  in-package stdlib fallback.
- Migrations — `Config(..., migrations=[fn1, fn2])` runs callables in
  order whenever the on-disk `_version` differs from the schema's
  `_version` default. Failures wrap to `MigrationError`.
- TOML reads via stdlib `tomllib` (Python 3.11+). TOML writes via the
  optional `tomli_w` extra (`pip install codechu-config[toml]`).
- Public exceptions: `ConfigError`, `ValidationError`, `MigrationError`.
