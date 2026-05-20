"""codechu-config — schema-driven config with JSON+TOML and migrations.

Public API
----------
- :class:`Field`        — schema element with validation rules.
- :class:`Schema`       — collection of fields keyed by dotted name.
- :class:`Config`       — runtime config bound to a file path.
- :class:`ConfigError`  — base exception.
- :class:`ValidationError`
- :class:`MigrationError`
"""

from __future__ import annotations

from ._exceptions import ConfigError, MigrationError, ValidationError
from .config import Config, Migration
from .field import Field
from .schema import Schema

__all__ = [
    "Config",
    "ConfigError",
    "Field",
    "Migration",
    "MigrationError",
    "Schema",
    "ValidationError",
]

__version__ = "0.1.0"
