"""Base62 short-code generation utilities."""
from __future__ import annotations

import secrets

# Base62 alphabet: digits + lowercase + uppercase. URL-safe and unambiguous.
ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
DEFAULT_LENGTH = 7


def generate_code(length: int = DEFAULT_LENGTH) -> str:
    """Return a cryptographically random base62 code of the given length."""
    return "".join(secrets.choice(ALPHABET) for _ in range(length))
