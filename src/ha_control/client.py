from __future__ import annotations

import sys
from typing import Any

import requests

from ha_control.config import load_config


class HAClient:
    """Thin wrapper around the Home Assistant REST API."""

    def __init__(self) -> None:
        self.base_url, token = load_config()
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
            }
        )

    def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        url = f"{self.base_url}/api/{path}"
        try:
            resp = self.session.request(method, url, **kwargs)
        except requests.ConnectionError as exc:
            print(f"Error: cannot connect to Home Assistant at {self.base_url}", file=sys.stderr)
            raise SystemExit(1) from exc

        if resp.status_code == 401:
            print("Error: authentication failed — check HA_TOKEN", file=sys.stderr)
            raise SystemExit(1)
        resp.raise_for_status()
        return resp.json()

    # --- State endpoints ---

    def get_states(self) -> list[dict[str, Any]]:
        return self._request("GET", "states")

    def get_state(self, entity_id: str) -> dict[str, Any]:
        return self._request("GET", f"states/{entity_id}")

    def list_entities(self, domain: str | None = None) -> list[dict[str, Any]]:
        states = self.get_states()
        if domain:
            states = [s for s in states if s["entity_id"].startswith(f"{domain}.")]
        return states

    # --- Service endpoints ---

    def call_service(
        self, domain: str, service: str, data: dict[str, Any] | None = None
    ) -> list[dict[str, Any]]:
        return self._request("POST", f"services/{domain}/{service}", json=data or {})

    def turn_on(self, entity_id: str, **service_data: Any) -> list[dict[str, Any]]:
        data: dict[str, Any] = {"entity_id": entity_id, **service_data}
        return self.call_service("light", "turn_on", data)

    def turn_off(self, entity_id: str, **service_data: Any) -> list[dict[str, Any]]:
        data: dict[str, Any] = {"entity_id": entity_id, **service_data}
        return self.call_service("light", "turn_off", data)
