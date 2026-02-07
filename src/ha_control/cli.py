from __future__ import annotations

import json

import typer

from ha_control.client import HAClient
from ha_control.commands.light import app as light_app
from ha_control.output import print_json

app = typer.Typer(help="Home Assistant CLI tool.")
app.add_typer(light_app, name="light")


@app.callback()
def main(
    ctx: typer.Context,
    use_json: bool = typer.Option(False, "--json", help="Output as JSON"),
) -> None:
    ctx.ensure_object(dict)
    ctx.obj["json"] = use_json


@app.command()
def raw(
    ctx: typer.Context,
    domain: str = typer.Argument(..., help="Service domain, e.g. light"),
    service: str = typer.Argument(..., help="Service name, e.g. turn_on"),
    data: str | None = typer.Argument(
        None, help='JSON service data, e.g. \'{"entity_id":"light.x"}\''
    ),
) -> None:
    """Call any Home Assistant service directly."""
    client = HAClient()

    payload = {}
    if data:
        try:
            payload = json.loads(data)
        except json.JSONDecodeError as e:
            typer.echo(f"Error: invalid JSON — {e}", err=True)
            raise typer.Exit(1) from None

    result = client.call_service(domain, service, payload)

    if ctx.obj.get("json"):
        print_json(result)
    else:
        typer.echo(f"Called {domain}.{service} — {len(result)} entity(ies) affected")
