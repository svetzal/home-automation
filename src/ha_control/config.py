import os
import sys

from dotenv import load_dotenv


def _find_dotenv() -> str | None:
    """Walk up from cwd looking for .env."""
    d = os.getcwd()
    while True:
        candidate = os.path.join(d, ".env")
        if os.path.isfile(candidate):
            return candidate
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def load_config() -> tuple[str, str]:
    """Return (ha_url, ha_token) from environment / .env file.

    Exits with a clear message if either variable is missing.
    """
    dotenv_path = _find_dotenv()
    if dotenv_path:
        load_dotenv(dotenv_path)

    ha_url = os.environ.get("HA_URL")
    ha_token = os.environ.get("HA_TOKEN")

    missing = []
    if not ha_url:
        missing.append("HA_URL")
    if not ha_token:
        missing.append("HA_TOKEN")

    if missing:
        print(
            f"Error: missing environment variable(s): {', '.join(missing)}\n"
            f"Set them in your shell or create a .env file (see .env.example).",
            file=sys.stderr,
        )
        raise SystemExit(1)

    return ha_url.rstrip("/"), ha_token
