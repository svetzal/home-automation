# Architecture

Overview of the ha-control codebase for contributors.

## Module layout

```
src/ha_control/
  cli.py          # Typer app, global --json flag, raw command
  client.py       # HAClient — REST API wrapper
  config.py       # .env loading, env var validation
  output.py       # Shared formatters (table, JSON, entity state)
  commands/
    light.py      # Light subcommand (ls, get, on, off)
```

## How it fits together

```
CLI (typer)  ──>  HAClient  ──>  Home Assistant REST API
     │                │
     ▼                ▼
  output.py       config.py
```

1. **`cli.py`** defines the root Typer app with the `--json` global flag and the `raw` command. It registers domain-specific sub-apps (like `light`).
2. **`config.py`** loads `HA_URL` and `HA_TOKEN` from environment variables or a `.env` file found by walking up the directory tree.
3. **`client.py`** provides `HAClient`, a thin wrapper around the HA REST API using `requests.Session` for persistent auth headers.
4. **`output.py`** contains shared formatters — `print_json`, `print_table`, and `print_entity_state` — used by all commands.
5. **`commands/light.py`** is the light domain subcommand, demonstrating the pattern for adding new domains.

## Key patterns

### Global `--json` flag

The `--json` flag is defined on the root app's callback and stored in `ctx.obj["json"]`. Commands access it via:

```python
if ctx.obj.get("json"):
    print_json(data)
    return
```

Because it's on the root callback, users must place `--json` before the subcommand: `ha --json light ls`.

### Domain subcommands

Each domain (e.g. lights) is a separate Typer sub-app registered in `cli.py`:

```python
from ha_control.commands.light import app as light_app
app.add_typer(light_app, name="light")
```

## Adding a new domain

To add support for a new entity domain (e.g. `switch`, `climate`), follow these steps:

### 1. Create the command module

Create `src/ha_control/commands/<domain>.py`:

```python
from __future__ import annotations

from typing import Optional

import typer

from ha_control.client import HAClient
from ha_control.output import print_entity_state, print_json, print_table

app = typer.Typer(help="Control <domain> entities.")


def _get_json_flag(ctx: typer.Context) -> bool:
    return ctx.obj and ctx.obj.get("json", False)


@app.command("ls")
def ls(
    ctx: typer.Context,
    filter: Optional[str] = typer.Argument(None, help="Substring filter"),
) -> None:
    """List <domain> entities."""
    client = HAClient()
    entities = client.list_entities("<domain>")

    if filter:
        f = filter.lower()
        entities = [
            e for e in entities
            if f in e["entity_id"].lower()
            or f in e.get("attributes", {}).get("friendly_name", "").lower()
        ]

    if _get_json_flag(ctx):
        print_json(entities)
        return

    rows = [
        {
            "entity_id": e["entity_id"],
            "state": e["state"],
            "friendly_name": e.get("attributes", {}).get("friendly_name", ""),
        }
        for e in entities
    ]
    print_table(rows, ["entity_id", "state", "friendly_name"])
```

### 2. Register in `cli.py`

Add the import and registration:

```python
from ha_control.commands.<domain> import app as <domain>_app
app.add_typer(<domain>_app, name="<domain>")
```

### 3. Add domain-specific methods to `HAClient` (optional)

If the domain needs specialized API calls beyond `call_service`, add them to `client.py`. For simple on/off domains, the existing `call_service` method is sufficient — use it via the `raw` command pattern:

```python
result = client.call_service("<domain>", "turn_on", {"entity_id": entity_id})
```

### 4. Document the new commands

Add a section to `docs/commands.md` following the pattern of the existing `ha light` section.
