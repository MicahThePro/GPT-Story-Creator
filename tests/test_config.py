import os

import story_creator.config as config_module
from story_creator.config import DEFAULT_MODEL, Settings, load_settings, missing_key_message


def test_default_model_is_grok_47():
    assert DEFAULT_MODEL == "grok-4.7"


def test_load_settings_defaults(monkeypatch):
    monkeypatch.delenv("XAI_API_KEY", raising=False)
    monkeypatch.delenv("XAI_MODEL", raising=False)
    monkeypatch.delenv("XAI_BASE_URL", raising=False)
    settings = load_settings()
    assert settings.api_key is None
    assert settings.model == "grok-4.7"
    assert settings.base_url == "https://api.x.ai/v1"
    assert not settings.has_api_key


def test_load_settings_from_env(monkeypatch):
    monkeypatch.setenv("XAI_API_KEY", "test-key")
    monkeypatch.setenv("XAI_MODEL", "grok-4.6")
    settings = load_settings()
    assert settings.api_key == "test-key"
    assert settings.model == "grok-4.6"
    assert settings.has_api_key


def test_missing_key_message_mentions_xai(monkeypatch):
    msg = missing_key_message()
    assert "XAI_API_KEY" in msg
    assert "console.x.ai" in msg