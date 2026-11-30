from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

DEFAULT_BASE_URL = "https://api.x.ai/v1"
DEFAULT_MODEL = "grok-4.7"


@dataclass(frozen=True)
class Settings:
    api_key: str | None
    model: str
    base_url: str

    @property
    def has_api_key(self) -> bool:
        return bool(self.api_key and self.api_key.strip())


def load_settings() -> Settings:
    return Settings(
        api_key=os.environ.get("XAI_API_KEY"),
        model=os.environ.get("XAI_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL,
        base_url=(os.environ.get("XAI_BASE_URL", DEFAULT_BASE_URL).strip() or DEFAULT_BASE_URL),
    )


def missing_key_message() -> str:
    return (
        "No xAI API key found.\n\n"
        "1. Sign up / log in at https://console.x.ai/\n"
        "2. Create an API key\n"
        "3. Set it in your environment:\n"
        "     export XAI_API_KEY='your_key_here'\n"
        "   Or copy .env.example to .env and fill in XAI_API_KEY.\n"
    )