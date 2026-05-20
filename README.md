```text
              .    .  c o d e c h u  .    .
           .   \  |  /  c o n f i g  \  |   .
        ((((( ── (( ⚙ )) ──────────── (( ⚙ )) ── )))))
           '   /  |  \                /  |   '
              '    '  schema · dotted · atomic
```

[![PyPI](https://img.shields.io/pypi/v/codechu-config.svg)](https://pypi.org/project/codechu-config/)
[![Python](https://img.shields.io/pypi/pyversions/codechu-config.svg)](https://pypi.org/project/codechu-config/)
[![CI](https://github.com/codechu/config-py/actions/workflows/ci.yml/badge.svg)](https://github.com/codechu/config-py/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

> *Schema-first config. Validates on set. Saves atomically. Migrates on load.*

# codechu-config

Schema-driven configuration for Python. JSON + TOML backends, dotted-key
access, atomic save, and forward migrations. Pure stdlib (`tomli_w` is
the only optional dependency, needed only when writing TOML).

```bash
pip install codechu-config           # JSON-only
pip install "codechu-config[toml]"   # adds TOML write support
```

## What it gives you

- **Schema validation** — types, choices, ranges, required fields, all
  enforced on every `set`.
- **Dotted keys** — `cfg.set("watchdog.threshold", 90)` writes nested
  structure; `cfg.get("watchdog.threshold")` reads it back.
- **Atomic save** — tempfile-in-same-dir + `fsync` + `os.replace`. A
  crash mid-write leaves the previous content intact, never garbage.
  If [`codechu-fs`](https://github.com/codechu/codechu-fs-py) is
  installed it is used transparently; otherwise the stdlib fallback
  ships in-package.
- **Migrations** — point the `Config` at a list of callables; they run
  in order whenever the on-disk `_version` differs from the schema's
  default.
- **JSON + TOML** — JSON by default (zero deps). TOML reads via stdlib
  `tomllib` (Python 3.11+); TOML writes need the optional `tomli_w`.
- **Dict sugar** — `cfg["language"] = "tr"`, `"language" in cfg`.

## Quick start

```python
from codechu_config import Config, Field, Schema

schema = Schema({
    "_version": Field(int, default=1),
    "language": Field(str, default="en", choices=["en", "tr"]),
    "watchdog.threshold": Field(int, default=90, range=(0, 100)),
    "watchdog.enabled": Field(bool, default=True),
})

cfg = Config(schema, "~/.config/myapp/config.json").load()
cfg.set("language", "tr")
cfg.set("watchdog.threshold", 75)
cfg.save()                       # atomic
```

### Bulk update with all-or-nothing semantics

```python
try:
    cfg.update({"language": "tr", "watchdog.threshold": 200})
except ValidationError:
    pass                         # nothing changed; original values intact
```

### Migrations

```python
def v1_to_v2(data):
    data["language"] = data.pop("lang", "en")
    data["_version"] = 2
    return data

cfg = Config(schema, path, migrations=[v1_to_v2]).load()
```

Migrations run only when the on-disk `_version` does not match the
schema default. Each migration is responsible for bumping `_version`.

### TOML backend

```python
cfg = Config(schema, "~/.config/myapp/config.toml", format="toml").load()
```

Reading TOML uses the stdlib `tomllib` (Python 3.11+). Writing TOML
requires `pip install codechu-config[toml]`.

## API reference

### `Field`

| Parameter | Purpose |
|---|---|
| `type` | Coerced + checked type: `str`, `int`, `float`, `bool`, `list`, `dict`, or `None` for any. |
| `default` | Used when the key is absent on load. |
| `choices` | Iterable of allowed values; checked after coercion. |
| `range` | `(low, high)` inclusive numeric bounds. |
| `required` | If `True`, missing keys raise on load/validate. |
| `doc` | Human description for tooling. |

### `Schema`

| Method | Purpose |
|---|---|
| `Schema({name: Field, ...})` | Build a schema. Names may be dotted (`"watchdog.threshold"`). |
| `.defaults()` | Fresh nested dict of all defaults. |
| `.validate(data)` | Return a coerced + validated copy; raise `ValidationError` on failure. |
| `.field(name)` | Look up a single field. |

### `Config`

| Method | Purpose |
|---|---|
| `Config(schema, path, format="json", migrations=None)` | Construct. |
| `.load()` | Read file (or use defaults), migrate, validate. |
| `.save()` | Atomically write current state. |
| `.get(key, default=None)` | Dotted-key read. |
| `.set(key, value)` | Validated dotted-key write. |
| `.update({key: value, ...})` | All-or-nothing bulk update. |
| `cfg[key]` / `cfg[key] = value` | Dict sugar over `get` / `set`. |
| `.as_dict()` | Deep-ish copy of current data. |

## Exceptions

- `ConfigError` — base.
- `ValidationError` — raised by `Field`, `Schema`, and `Config.set`.
- `MigrationError` — raised when a migration callable fails or returns
  a non-dict.

## Documentation

- [API reference](docs/API.md) — every public symbol, signatures, edge cases

## Codechu family

Companion libraries from the Codechu Python ecosystem:

| Library | Purpose |
|---------|---------|
| [codechu-fmt](https://pypi.org/project/codechu-fmt/) | Human-readable formatting — sizes, durations, rates, percent |
| [codechu-meter](https://pypi.org/project/codechu-meter/) | Timing primitives — Stopwatch, ETA, percentile, histogram |
| [codechu-spark](https://pypi.org/project/codechu-spark/) | Unicode sparklines, mini bar charts, heatmaps |
| [codechu-cli](https://pypi.org/project/codechu-cli/) | CLI primitives — colors, progress, spinners, prompts, table |
| [codechu-events](https://pypi.org/project/codechu-events/) | Thread-safe multi-channel pub/sub bus with replay |
| [codechu-xdg](https://pypi.org/project/codechu-xdg/) | XDG Base Directory helpers, vendor-namespaced |
| [codechu-treeviz](https://pypi.org/project/codechu-treeviz/) | Tree visualization — treemap, sunburst, icicle, flame |
| [codechu-fs](https://pypi.org/project/codechu-fs/) | Filesystem primitives — atomic write, XDG trash, safe walk |
| [codechu-term](https://pypi.org/project/codechu-term/) | Terminal capability detection, alt buffer, raw mode |
| [codechu-color](https://pypi.org/project/codechu-color/) | Color palettes, WCAG contrast, color-blind variants |
| [codechu-treedata](https://pypi.org/project/codechu-treedata/) | N-ary tree data structures and algorithms |
| [codechu-log](https://pypi.org/project/codechu-log/) | Structured logging — context, JSON, rotation, redaction |
| [codechu-i18n](https://pypi.org/project/codechu-i18n/) | Internationalization — locale, plural rules, RTL |
| [codechu-ipc](https://pypi.org/project/codechu-ipc/) | Local IPC — Unix socket, FIFO, JSON-line protocol |

## Credits

- Schema concept inspired by Pydantic, kept lightweight; TOML via stdlib `tomllib` (read) + optional `tomli_w` (write).

## License

MIT — see [LICENSE](LICENSE).

Part of [Codechu](https://github.com/codechu).
