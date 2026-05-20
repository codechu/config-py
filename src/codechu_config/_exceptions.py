"""Public exception hierarchy for codechu-config."""

from __future__ import annotations


class ConfigError(Exception):
    """Base error for all codechu-config failures."""


class ValidationError(ConfigError):
    """A value failed schema validation (type, choices, range, required)."""


class MigrationError(ConfigError):
    """A migration callable failed or produced an invalid result."""
