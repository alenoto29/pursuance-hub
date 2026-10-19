"""Adapters T1-T4. Each returns a Reply or raises ProviderError / Unavailable; none runs tools for the model."""
import os
from dataclasses import dataclass, field

from box.errorclass import ProviderError  # noqa: F401  (re-export for adapters)


@dataclass
class Reply:
    text: str
    tokens_in: int = 0
    tokens_out: int = 0
    model: str = ''
    quota: dict = field(default=None)


class Unavailable(Exception):
    """The provider can't be used right now (not installed, not running, no account home)."""


def clean_env(prefixes, names=()):
    """Child environment without paid-API keys or endpoint overrides (only subscription logins)."""
    return {k: v for k, v in os.environ.items() if not k.startswith(tuple(prefixes)) and k not in names}
