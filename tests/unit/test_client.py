from __future__ import annotations

from unittest.mock import MagicMock

from ha_control.client import HAClient


class TestHAClientInit:
    """Tests for HAClient construction."""

    def test_sets_auth_header(self, ha_client: HAClient, mock_session: MagicMock) -> None:
        mock_session.headers.update.assert_called_once()
        headers = mock_session.headers.update.call_args[0][0]
        assert headers["Authorization"] == "Bearer test-token"
        assert headers["Content-Type"] == "application/json"

    def test_base_url_stored(self, ha_client: HAClient) -> None:
        assert ha_client.base_url == "http://ha.local:8123"


class TestHAClientRequests:
    """Tests for HAClient API methods."""

    def test_get_states(self, ha_client: HAClient, mock_session: MagicMock) -> None:
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = [{"entity_id": "light.x", "state": "on"}]
        mock_session.request.return_value = mock_resp

        result = ha_client.get_states()
        assert result == [{"entity_id": "light.x", "state": "on"}]
        mock_session.request.assert_called_once_with(
            "GET", "http://ha.local:8123/api/states"
        )

    def test_get_state(self, ha_client: HAClient, mock_session: MagicMock) -> None:
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {"entity_id": "light.x", "state": "on"}
        mock_session.request.return_value = mock_resp

        result = ha_client.get_state("light.x")
        assert result["entity_id"] == "light.x"

    def test_call_service(self, ha_client: HAClient, mock_session: MagicMock) -> None:
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = [{"entity_id": "light.x"}]
        mock_session.request.return_value = mock_resp

        result = ha_client.call_service("light", "turn_on", {"entity_id": "light.x"})
        assert len(result) == 1
        mock_session.request.assert_called_once_with(
            "POST",
            "http://ha.local:8123/api/services/light/turn_on",
            json={"entity_id": "light.x"},
        )

    def test_list_entities_filters_domain(
        self, ha_client: HAClient, mock_session: MagicMock
    ) -> None:
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = [
            {"entity_id": "light.x", "state": "on"},
            {"entity_id": "switch.y", "state": "off"},
        ]
        mock_session.request.return_value = mock_resp

        result = ha_client.list_entities("light")
        assert len(result) == 1
        assert result[0]["entity_id"] == "light.x"

    def test_auth_failure_exits(self, ha_client: HAClient, mock_session: MagicMock) -> None:
        mock_resp = MagicMock()
        mock_resp.status_code = 401
        mock_session.request.return_value = mock_resp

        import pytest

        with pytest.raises(SystemExit):
            ha_client.get_states()

    def test_connection_error_exits(
        self, ha_client: HAClient, mock_session: MagicMock
    ) -> None:
        import requests

        mock_session.request.side_effect = requests.ConnectionError("refused")

        import pytest

        with pytest.raises(SystemExit):
            ha_client.get_states()
