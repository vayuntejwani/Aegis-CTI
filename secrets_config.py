"""Server-side environment and secret loader.

Loads key-value pairs from a local `.env` file (gitignored) into `os.environ`
without overwriting already-configured OS environment variables. All API keys
and secrets remain strictly on the server and are never exposed to clients.
"""

import os
from pathlib import Path
from typing import Optional

_PROJECT_ROOT = Path(__file__).resolve().parent
_ENV_LOADED = False


def load_env(env_path: Optional[Path] = None) -> None:
    """Load variables from `.env` into `os.environ` if not already set."""
    global _ENV_LOADED
    if _ENV_LOADED and env_path is None:
        return

    target = env_path or (_PROJECT_ROOT / ".env")
    if not target.is_file():
        _ENV_LOADED = True
        return

    with target.open("r", encoding="utf-8") as fh:
        for raw_line in fh:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key = key.strip()
            if key.startswith("export "):
                key = key[7:].strip()
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
                value = value[1:-1]
            if key and key not in os.environ:
                os.environ[key] = value

    if env_path is None:
        _ENV_LOADED = True


def get_secret(name: str, default: Optional[str] = None, required: bool = False) -> Optional[str]:
    """Retrieve a secret from server environment variables."""
    load_env()
    value = os.environ.get(name)
    if value is None or value == "":
        if required:
            raise RuntimeError(f"Required server secret '{name}' is not set in environment or .env")
        return default
    return value
