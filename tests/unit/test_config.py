from __future__ import annotations

import pytest

from ha_control.config import load_config


class TestLoadConfig:
    """Tests for load_config()."""

    def test_returns_url_and_token(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("HA_URL", "http://ha.local:8123")
        monkeypatch.setenv("HA_TOKEN", "tok-abc")
        monkeypatch.setattr("ha_control.config._find_dotenv", lambda: None)

        url, token = load_config()
        assert url == "http://ha.local:8123"
        assert token == "tok-abc"

    def test_strips_trailing_slash(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("HA_URL", "http://ha.local:8123/")
        monkeypatch.setenv("HA_TOKEN", "tok-abc")
        monkeypatch.setattr("ha_control.config._find_dotenv", lambda: None)

        url, _ = load_config()
        assert url == "http://ha.local:8123"

    def test_missing_url_exits(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("HA_URL", raising=False)
        monkeypatch.setenv("HA_TOKEN", "tok-abc")
        monkeypatch.setattr("ha_control.config._find_dotenv", lambda: None)

        with pytest.raises(SystemExit):
            load_config()

    def test_missing_token_exits(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("HA_URL", "http://ha.local:8123")
        monkeypatch.delenv("HA_TOKEN", raising=False)
        monkeypatch.setattr("ha_control.config._find_dotenv", lambda: None)

        with pytest.raises(SystemExit):
            load_config()

    def test_both_missing_exits(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("HA_URL", raising=False)
        monkeypatch.delenv("HA_TOKEN", raising=False)
        monkeypatch.setattr("ha_control.config._find_dotenv", lambda: None)

        with pytest.raises(SystemExit):
            load_config()
