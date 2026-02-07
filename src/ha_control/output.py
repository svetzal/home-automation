from __future__ import annotations

import json
from typing import Any

from rich.console import Console
from rich.table import Table

console = Console()


def print_json(data: Any) -> None:
    print(json.dumps(data, indent=2, default=str))


def print_table(rows: list[dict[str, Any]], columns: list[str]) -> None:
    table = Table(show_header=True, header_style="bold")
    for col in columns:
        table.add_column(col)
    for row in rows:
        table.add_row(*(str(row.get(col, "")) for col in columns))
    console.print(table)


def print_entity_state(state: dict[str, Any]) -> None:
    attrs = state.get("attributes", {})
    console.print(f"[bold]{state['entity_id']}[/bold]")
    console.print(f"  state: {state['state']}")
    for key, val in sorted(attrs.items()):
        console.print(f"  {key}: {val}")
