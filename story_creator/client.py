from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import openai
from openai import APIConnectionError, APIStatusError, AuthenticationError, OpenAI

from story_creator.config import Settings


class StoryGenerator(Protocol):
    def next_line(self, system: str, user: str) -> str: ...


class GrokStoryClient:
    """Calls xAI Grok via the OpenAI-compatible Chat Completions API."""

    def __init__(self, settings: Settings, client: OpenAI | None = None) -> None:
        self._settings = settings
        self._client = client or OpenAI(
            api_key=settings.api_key,
            base_url=settings.base_url,
        )

    def next_line(self, system: str, user: str) -> str:
        try:
            response = self._client.chat.completions.create(
                model=self._settings.model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                temperature=0.95,
                max_tokens=200,
            )
        except AuthenticationError as exc:
            raise StoryClientError(
                "Authentication failed. Check that XAI_API_KEY is valid."
            ) from exc
        except APIConnectionError as exc:
            raise StoryClientError(
                "Could not reach the xAI API. Check your internet connection and try again."
            ) from exc
        except APIStatusError as exc:
            if exc.status_code == 429:
                raise StoryClientError(
                    "Rate limit hit. Wait a moment and try again."
                ) from exc
            raise StoryClientError(
                f"xAI API error ({exc.status_code}): {exc.message}"
            ) from exc
        except openai.OpenAIError as exc:
            raise StoryClientError(f"Unexpected API error: {exc}") from exc

        if not response.choices:
            raise StoryClientError("The API returned no choices.")

        message = response.choices[0].message
        text = (message.content or "").strip()
        if not text:
            raise StoryClientError("The API returned an empty story line.")
        return text


@dataclass
class StoryClientError(Exception):
    message: str

    def __str__(self) -> str:
        return self.message


class MockStoryClient:
    """Used in tests and offline demos."""

    def __init__(self, lines: list[str] | None = None) -> None:
        self._lines = list(lines or ["Jamal: \"bro the cafeteria mystery meat has aura today.\""])
        self._index = 0

    def next_line(self, system: str, user: str) -> str:
        if self._index >= len(self._lines):
            return "Narrator: The scene fades as the bell rings."
        line = self._lines[self._index]
        self._index += 1
        return line