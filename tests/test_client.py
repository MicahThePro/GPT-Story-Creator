from story_creator.client import MockStoryClient
from story_creator.prompts import build_scene_context


def test_mock_client_returns_lines():
    client = MockStoryClient(["Line one", "Line two"])
    assert client.next_line("sys", "user") == "Line one"
    assert client.next_line("sys", "user") == "Line two"


def test_build_scene_context_includes_subject_and_topic():
    ctx = build_scene_context("Band", "saxophone battle", [("Tyler", "saxophone")], ["prev"])
    assert "Band" in ctx
    assert "saxophone battle" in ctx
    assert "Tyler" in ctx
    assert "prev" in ctx


def test_run_exits_1_without_api_key(monkeypatch):
    from story_creator import cli

    monkeypatch.delenv("XAI_API_KEY", raising=False)
    monkeypatch.delenv("STORY_CREATOR_MOCK", raising=False)
    assert cli.run([]) == 1


def test_run_mock_mode_exits_cleanly(monkeypatch):
    from story_creator import cli

    monkeypatch.setenv("STORY_CREATOR_MOCK", "1")
    monkeypatch.delenv("XAI_API_KEY", raising=False)
    inputs = iter(["1", "test topic", "n", "n"])
    monkeypatch.setattr("builtins.input", lambda _prompt="": next(inputs))
    assert cli.run([]) == 0