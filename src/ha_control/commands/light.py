from __future__ import annotations

import typer

from ha_control.client import HAClient
from ha_control.output import print_entity_state, print_json, print_table

app = typer.Typer(help="Control lights.")


def _get_json_flag(ctx: typer.Context) -> bool:
    return ctx.obj and ctx.obj.get("json", False)


@app.command("ls")
def ls(
    ctx: typer.Context,
    filter: str | None = typer.Argument(
        None, help="Substring filter on entity_id or friendly_name"
    ),
) -> None:
    """List lights, with optional substring filter."""
    client = HAClient()
    entities = client.list_entities("light")

    if filter:
        f = filter.lower()
        entities = [
            e
            for e in entities
            if f in e["entity_id"].lower()
            or f in e.get("attributes", {}).get("friendly_name", "").lower()
        ]

    if _get_json_flag(ctx):
        print_json(
            [
                {
                    "entity_id": e["entity_id"],
                    "state": e["state"],
                    "friendly_name": e.get("attributes", {}).get("friendly_name", ""),
                }
                for e in entities
            ]
        )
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


@app.command("get")
def get(
    ctx: typer.Context,
    entity_id: str = typer.Argument(..., help="Full entity_id, e.g. light.bedroom"),
) -> None:
    """Show detailed state of a light."""
    client = HAClient()
    state = client.get_state(entity_id)

    if _get_json_flag(ctx):
        print_json(state)
        return

    print_entity_state(state)


@app.command("on")
def on(
    ctx: typer.Context,
    entity_id: str = typer.Argument(..., help="Full entity_id, e.g. light.bedroom"),
    hs: str | None = typer.Option(None, "--hs", help="Hue,Saturation (e.g. 300,80)"),
    brightness: int | None = typer.Option(None, "-b", "--brightness", help="Brightness 0-255"),
    color_temp: int | None = typer.Option(None, "--kelvin", help="Color temperature in Kelvin"),
    transition: float | None = typer.Option(
        None, "--transition", help="Transition time in seconds"
    ),
) -> None:
    """Turn on a light with optional color/brightness."""
    client = HAClient()
    kwargs: dict = {}

    if hs is not None:
        parts = hs.split(",")
        if len(parts) != 2:
            typer.echo("Error: --hs expects hue,saturation (e.g. 300,80)", err=True)
            raise typer.Exit(1)
        kwargs["hs_color"] = [float(parts[0]), float(parts[1])]

    if brightness is not None:
        kwargs["brightness"] = brightness

    if color_temp is not None:
        kwargs["color_temp_kelvin"] = color_temp

    if transition is not None:
        if (color_temp is not None or hs is not None) and brightness is not None:
            typer.echo(
                "Warning: TRADFRI bulbs may not handle brightness + color + transition "
                "simultaneously. Consider separate calls.",
                err=True,
            )
        kwargs["transition"] = transition

    result = client.turn_on(entity_id, **kwargs)

    if _get_json_flag(ctx):
        print_json(result)
        return

    typer.echo(f"Turned on {entity_id}")


@app.command("off")
def off(
    ctx: typer.Context,
    entity_id: str = typer.Argument(..., help="Full entity_id, e.g. light.bedroom"),
    transition: float | None = typer.Option(
        None, "--transition", help="Transition time in seconds"
    ),
) -> None:
    """Turn off a light."""
    client = HAClient()
    kwargs: dict = {}

    if transition is not None:
        kwargs["transition"] = transition

    result = client.turn_off(entity_id, **kwargs)

    if _get_json_flag(ctx):
        print_json(result)
        return

    typer.echo(f"Turned off {entity_id}")
