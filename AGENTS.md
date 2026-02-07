This file provides guidance to agents when working with code in this repository.

Make sure to use the python-craftsperson agent when doing work in this project.

## Project Overview

`ha-control` is a Python CLI tool wrapping the Home Assistant REST API. It provides the `ha` command for controlling smart home devices from the terminal.

## Development Commands

```bash
# Install in development mode (uses uv)
uv pip install -e .

# Run the CLI
ha --help
ha light ls
ha --json light get light.bedroom

# Serve documentation locally
uv pip install -e ".[docs]"
mkdocs serve
```

```bash
# Quality checks
ruff check src
ruff format --check src
pytest --cov --cov-report=term-missing
pip-audit

# Auto-fix
ruff check --fix src
ruff format src
```

## Architecture

```
CLI (typer)  ──>  HAClient  ──>  Home Assistant REST API
     │                │
     ▼                ▼
  output.py       config.py
```

- **`cli.py`** — Root Typer app. Defines global `--json` flag (stored in `ctx.obj["json"]`), `raw` command for direct service calls, and registers domain sub-apps.
- **`client.py`** — `HAClient` class using `requests.Session` with persistent auth headers. Methods: `get_states()`, `get_state()`, `list_entities()`, `call_service()`, `turn_on()`, `turn_off()`.
- **`config.py`** — Loads `HA_URL` and `HA_TOKEN` from environment or `.env` file (walks up directory tree to find it).
- **`output.py`** — Shared formatters: `print_json()`, `print_table()`, `print_entity_state()`.
- **`commands/light.py`** — Light domain sub-app (`ls`, `get`, `on`, `off`).

## Key Patterns

- **Global `--json` flag** must appear before the subcommand: `ha --json light ls`. Commands check via `ctx.obj.get("json")`.
- **Adding a new domain**: Create `commands/<domain>.py` with a Typer sub-app, register it in `cli.py` with `app.add_typer()`, optionally extend `HAClient`, and document in `docs/commands.md`. See `docs/architecture.md` for the full template.
- **TRADFRI hardware quirks**: Use `hs_color` (not `xy_color`). Cannot change brightness + color_temp + transition simultaneously.

## Configuration

Requires two environment variables (or `.env` file):
- `HA_URL` — Home Assistant base URL (e.g., `http://homeassistant.local:8123`)
- `HA_TOKEN` — Long-lived access token

