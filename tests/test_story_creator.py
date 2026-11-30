import importlib.util
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def load_module():
    os.environ["STORY_CREATOR_SKIP_BOOTSTRAP"] = "1"
    path = ROOT / "story-creator.py"
    spec = importlib.util.spec_from_file_location("story_creator_release", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["story_creator_release"] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def app():
    return load_module()


def test_parse_line(app):
    assert app.parse_line('Micah: "yo"') == ("Micah", '"yo"')
    assert app.parse_line("no colon here")[0] is None


def test_get_model_default(app, monkeypatch):
    monkeypatch.delenv("XAI_MODEL", raising=False)
    assert app.get_model() == "grok-4.7"


def test_get_model_override(app, monkeypatch):
    monkeypatch.setenv("XAI_MODEL", "grok-4.6")
    assert app.get_model() == "grok-4.6"


def test_load_api_key_from_env(app, monkeypatch):
    monkeypatch.setenv("XAI_API_KEY", "env-key-123")
    assert app.load_api_key() == "env-key-123"


def test_dbconfig_present():
    assert (ROOT / "important.dbconfig").is_file()


def test_continue_story_wrapup_flag(app, monkeypatch):
    monkeypatch.setattr(app, "api_chat", lambda _msgs: "Nia: *drops mic*")
    monkeypatch.setattr(app, "finalize_story", lambda: None)
    app.chat_history.clear()
    app.story_log.clear()
    app.wrap_up_counter = 2
    ended = app.continue_story(end_soon=True)
    assert ended is True
    assert app.wrap_up_counter == 3