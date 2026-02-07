from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from ha_control.client import HAClient


@pytest.fixture()
def mock_session(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    """Patch requests.Session so HAClient never makes real HTTP calls."""
    mock = MagicMock()
    monkeypatch.setattr("ha_control.client.requests.Session", lambda: mock)
    return mock


@pytest.fixture()
def ha_client(monkeypatch: pytest.MonkeyPatch, mock_session: MagicMock) -> HAClient:
    """Return an HAClient with mocked config and session."""
    monkeypatch.setenv("HA_URL", "http://ha.local:8123")
    monkeypatch.setenv("HA_TOKEN", "test-token")
    monkeypatch.setattr("ha_control.config._find_dotenv", lambda: None)
    return HAClient()
