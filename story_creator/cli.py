from __future__ import annotations

import sys

from story_creator.client import GrokStoryClient, MockStoryClient, StoryClientError, StoryGenerator
from story_creator.config import Settings, load_settings, missing_key_message
from story_creator.prompts import SYSTEM_PROMPT, build_scene_context

SUBJECTS = [
    "Math",
    "English",
    "Science",
    "Band",
    "Gym",
    "Art",
    "Lunch",
    "Other (type your own)",
]


def prompt_nonempty(label: str) -> str:
    while True:
        try:
            value = input(f"{label}: ").strip()
        except EOFError:
            print("\nNo input received. Exiting.")
            raise SystemExit(0)
        if value:
            return value
        print("  (Please type something — empty input isn't valid here.)")


def prompt_yes_no(label: str, default: bool = False) -> bool:
    hint = "Y/n" if default else "y/N"
    while True:
        try:
            raw = input(f"{label} [{hint}]: ").strip().lower()
        except EOFError:
            return default
        if not raw:
            return default
        if raw in {"y", "yes"}:
            return True
        if raw in {"n", "no"}:
            return False
        print("  (Type y or n.)")


def choose_subject() -> str:
    print("\nPick a class subject:")
    for i, name in enumerate(SUBJECTS, start=1):
        print(f"  {i}. {name}")
    while True:
        try:
            raw = input("Enter number (1-8): ").strip()
        except EOFError:
            raise SystemExit(0)
        if not raw:
            print("  (Pick a number from the list.)")
            continue
        if raw.isdigit():
            idx = int(raw)
            if idx == len(SUBJECTS):
                return prompt_nonempty("Custom subject")
            if 1 <= idx < len(SUBJECTS):
                return SUBJECTS[idx - 1]
        print("  (Invalid choice — try again.)")


def collect_characters() -> list[tuple[str, str | None]]:
    characters: list[tuple[str, str | None]] = []
    print("\nOptional: add characters (press Enter on name to finish).")
    while True:
        try:
            name = input("Character name (Enter to done): ").strip()
        except EOFError:
            break
        if not name:
            break
        try:
            item = input(f"  Item for {name} (optional, Enter to skip): ").strip()
        except EOFError:
            item = ""
        characters.append((name, item or None))
    return characters


def create_generator(settings: Settings) -> StoryGenerator:
    import os

    if os.environ.get("STORY_CREATOR_MOCK") == "1":
        return MockStoryClient()
    return GrokStoryClient(settings)


def run_story_loop(generator: StoryGenerator, subject: str, topic: str, characters: list[tuple[str, str | None]]) -> None:
    story: list[str] = []
    line_number = 0

    print("\n--- Story time (Ctrl+C to stop) ---\n")

    while True:
        context = build_scene_context(subject, topic, characters, story)
        try:
            line = generator.next_line(SYSTEM_PROMPT, context)
        except StoryClientError as exc:
            print(f"\nCouldn't get the next line: {exc}")
            if story:
                print("Your story so far is still below.")
            break

        line_number += 1
        story.append(line)
        print(f"[{line_number}] {line}\n")

        if not prompt_yes_no("Keep the chaos going?", default=True):
            break
        if line_number >= 50:
            print("(That's 50 lines — automatic scene wrap. You can always start a new one.)")
            break


def run(argv: list[str] | None = None) -> int:
    _ = argv  # reserved for future flags

    print("=" * 50)
    print("  AI Story Creator  (xAI Grok edition)")
    print("  Chaotic Gen-Z school scenes, one line at a time")
    print("=" * 50)

    settings = load_settings()
    if not settings.has_api_key and __import__("os").environ.get("STORY_CREATOR_MOCK") != "1":
        print(missing_key_message(), file=sys.stderr)
        return 1

    try:
        subject = choose_subject()
        topic = prompt_nonempty("\nStory topic / situation (e.g. 'rizz competition during a test')")
        if prompt_yes_no("\nAdd characters with optional items?", default=False):
            characters = collect_characters()
        else:
            characters = []

        generator = create_generator(settings)
        run_story_loop(generator, subject, topic, characters)

        print("\nThanks for making unhinged school lore. See you next period.")
        return 0
    except KeyboardInterrupt:
        print("\n\nStopped — no cap, you dipped out of class. Bye!")
        return 130


def main() -> None:
    raise SystemExit(run())