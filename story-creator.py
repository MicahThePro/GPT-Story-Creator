"""
AI Story Creator — terminal Gen-Z school scenes (one line at a time).

Based on release v1.2.1; uses xAI Grok instead of OpenAI GPT-4o-mini.
Set STORY_CREATOR_SKIP_BOOTSTRAP=1 to import without pygame/TTS bootstrap (tests).
"""

from __future__ import annotations

import os
import sys

SKIP_BOOTSTRAP = os.environ.get("STORY_CREATOR_SKIP_BOOTSTRAP") == "1"
DEFAULT_BASE_URL = "https://api.x.ai/v1"
DEFAULT_MODEL = "grok-4.7"
KEY_FILE = os.path.expanduser("~/.xai_key")
LEGACY_KEY_FILE = os.path.expanduser("~/.openai_key")

if os.name == "nt" and not SKIP_BOOTSTRAP:
    import ctypes

    kernel32 = ctypes.windll.kernel32
    kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)

REQUIRED_PACKAGES = ["openai", "pygame", "edge-tts"]


def install_missing_packages() -> None:
    import subprocess

    for package in REQUIRED_PACKAGES:
        try:
            __import__(package.replace("-", "_"))
        except ImportError:
            print(f"📦 Installing missing package: {package}...")
            try:
                subprocess.check_call(
                    [sys.executable, "-m", "pip", "install", package],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            except subprocess.CalledProcessError:
                print(
                    f"❌ Could not install {package}. "
                    f"Try: pip install -r requirements.txt"
                )
                sys.exit(1)


if not SKIP_BOOTSTRAP:
    os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
    install_missing_packages()

import openai
from openai import APIConnectionError, APIStatusError, AuthenticationError, OpenAI

if not SKIP_BOOTSTRAP:
    import asyncio
    import glob
    import threading
    import time
    from asyncio import Queue  # noqa: F401

    import edge_tts
    import pygame

    tts_queue = None
    tts_loop = None

    def start_tts_loop() -> None:
        global tts_queue, tts_loop

        tts_loop = asyncio.new_event_loop()
        asyncio.set_event_loop(tts_loop)
        tts_queue = asyncio.Queue()

        async def tts_worker() -> None:
            while True:
                name, line = await tts_queue.get()
                try:
                    await safe_speak(name, line)
                except Exception as exc:
                    print("TTS Worker Error:", exc)
                tts_queue.task_done()

        tts_loop.create_task(tts_worker())
        tts_loop.run_forever()

    threading.Thread(target=start_tts_loop, daemon=True).start()
    pygame.mixer.init()
else:
    tts_queue = None
    tts_loop = None

# Optional bundled ffmpeg (Windows release zip); harmless if missing on Linux/macOS
_ffmpeg_bin = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ffmpeg", "bin")
if os.path.isdir(_ffmpeg_bin):
    os.environ["PATH"] = os.environ.get("PATH", "") + os.pathsep + _ffmpeg_bin

tts_enabled = False
color_enabled = True
male_voices = ["en-US-GuyNeural", "en-US-DavisNeural", "en-US-BrandonNeural"]
female_voices = ["en-US-JennyNeural", "en-US-AriaNeural", "en-US-AshleyNeural"]
character_voices: dict[str, str] = {}

client: OpenAI | None = None
story_log: list[str] = []
chat_history: list[dict[str, str]] = []
wrap_up_counter = 0
stop_triggered = False
characters_so_far: set[str] = set()
auto_next = False
items_text = ""

required_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "important.dbconfig")

if not SKIP_BOOTSTRAP and not os.path.exists(required_file):
    print(
        "❌ ERROR: Missing required file 'important.dbconfig'. "
        "Please download it from the GitHub release page."
    )
    sys.exit(1)

MICAH_STUFF = ""
if os.path.exists(required_file):
    import base64

    with open(required_file, encoding="utf-8") as f:
        encoded_stuff = f.read()
    MICAH_STUFF = base64.b64decode(encoded_stuff.encode("utf-8")).decode("utf-8")


def get_model() -> str:
    return (os.environ.get("XAI_MODEL") or DEFAULT_MODEL).strip() or DEFAULT_MODEL


def create_client(api_key: str) -> OpenAI:
    base_url = (os.environ.get("XAI_BASE_URL") or DEFAULT_BASE_URL).strip() or DEFAULT_BASE_URL
    return OpenAI(api_key=api_key, base_url=base_url)


def missing_key_help() -> None:
    print(
        "❌ No xAI API key.\n"
        "  • Set environment variable: export XAI_API_KEY='your_key'\n"
        "  • Or enter it when prompted (saved to ~/.xai_key)\n"
        "  • Get a key: https://console.x.ai/\n"
    )


def load_api_key() -> str | None:
    env_key = os.environ.get("XAI_API_KEY", "").strip()
    if env_key:
        return env_key
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, encoding="utf-8") as f:
            return f.read().strip()
    if os.path.exists(LEGACY_KEY_FILE):
        with open(LEGACY_KEY_FILE, encoding="utf-8") as f:
            legacy = f.read().strip()
        if legacy:
            print(
                "ℹ️ Found ~/.openai_key — xAI uses a different key. "
                "Save your xAI key with reset-key after migrating."
            )
    try:
        key = input("🔑 Enter your xAI API key: ").strip()
    except EOFError:
        missing_key_help()
        return None
    if not key:
        missing_key_help()
        return None
    with open(KEY_FILE, "w", encoding="utf-8") as f:
        f.write(key)
    print("✅ API key saved to ~/.xai_key for future runs!")
    return key


def colorize(name: str | None, line: str) -> str:
    if not color_enabled:
        return f"{name}: {line}" if name else line

    colors = {
        "teacher": "\033[94m",
        "student": "\033[92m",
        "reset": "\033[0m",
    }
    teachers = [
        "Ms. Jenkins",
        "Mr. Rivera",
        "Mrs. Taylor",
        "Coach Blake",
        "Dr. Martinez",
        "Ms. Young",
        "Mr. Patel",
        "Mrs. Brown",
    ]
    if name is None:
        return f"{colors['student']}{line}{colors['reset']}"
    role = "teacher" if name in teachers else "student"
    return f"{colors[role]}{name}: {line}{colors['reset']}"


def guess_gender(name: str) -> str:
    return (
        "female"
        if name
        in [
            "Ava",
            "Zoe",
            "Luna",
            "Emma",
            "Nia",
            "Ms. Jenkins",
            "Mrs. Taylor",
            "Mrs. Brown",
            "Ms. Young",
        ]
        else "male"
    )


def parse_line(text: str) -> tuple[str | None, str]:
    if ":" not in text:
        return None, text
    name, line = text.split(":", 1)
    return name.strip(), line.strip()


def api_chat(messages: list[dict[str, str]]) -> str:
    if client is None:
        raise RuntimeError("API client not initialized")
    try:
        response = client.chat.completions.create(
            model=get_model(),
            messages=messages,
        )
    except AuthenticationError:
        print("❌ Authentication failed — check your XAI_API_KEY.")
        sys.exit(1)
    except APIConnectionError:
        print("❌ Network error — could not reach xAI. Check your connection.")
        sys.exit(1)
    except APIStatusError as exc:
        if exc.status_code == 429:
            print("❌ Rate limited by xAI. Wait a moment and try again.")
        else:
            print(f"❌ xAI API error ({exc.status_code}): {exc.message}")
        sys.exit(1)
    except openai.OpenAIError as exc:
        print(f"❌ Unexpected API error: {exc}")
        sys.exit(1)

    if not response.choices:
        print("❌ API returned no story line.")
        sys.exit(1)
    content = (response.choices[0].message.content or "").strip()
    if not content:
        print("❌ API returned an empty story line.")
        sys.exit(1)
    return content


def enqueue_tts(name: str, line: str) -> None:
    if not tts_enabled or SKIP_BOOTSTRAP or not tts_loop or not tts_queue:
        return
    import asyncio

    asyncio.run_coroutine_threadsafe(tts_queue.put((name, line)), tts_loop)


async def speak(name: str, line: str) -> None:
    if not tts_enabled or SKIP_BOOTSTRAP:
        return

    import uuid

    import edge_tts
    import pygame

    gender = guess_gender(name)
    if name not in character_voices:
        if gender == "male" and male_voices:
            character_voices[name] = male_voices.pop(0)
        elif gender == "female" and female_voices:
            character_voices[name] = female_voices.pop(0)
        else:
            character_voices[name] = "en-US-JennyNeural"

    voice = character_voices[name]
    communicate = edge_tts.Communicate(text=line, voice=voice)
    filename = f"temp_{uuid.uuid4().hex}.mp3"

    try:
        await communicate.save(filename)
    except Exception as exc:
        print("🛑 TTS ERROR:", exc)
        return

    try:
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)
    except Exception as exc:
        print("💥 AUDIO ERROR:", exc)

    await asyncio.sleep(0.3)


async def safe_speak(name: str, line: str) -> None:
    await asyncio.sleep(0.5)
    await speak(name, line)


def finalize_story() -> None:
    print("🎉 STORY COMPLETE! THANKS FOR PLAYING THROUGH AI STORY CREATOR 🎉")
    with open("story_log.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(story_log))
    if not SKIP_BOOTSTRAP:
        import glob

        for temp_file in glob.glob("temp_*.mp3"):
            try:
                os.remove(temp_file)
            except OSError:
                pass


def extract_character(line: str) -> None:
    if ":" in line:
        characters_so_far.add(line.split(":")[0].strip())


def start_story(class_name: str, topic: str) -> None:
    import random
    import re

    global characters_so_far
    characters_so_far = set()

    all_teachers = [
        "Ms. Jenkins",
        "Mr. Rivera",
        "Mrs. Taylor",
        "Coach Blake",
        "Dr. Martinez",
        "Ms. Young",
        "Mr. Patel",
        "Mrs. Brown",
    ]
    all_students = [
        "Micah",
        "Jayden",
        "Zoe",
        "Ava",
        "Liam",
        "Noah",
        "Emma",
        "Amari",
        "Kai",
        "Luna",
        "Ethan",
        "Nia",
        "Jaxon",
    ]

    assigned_names = []
    if items_text:
        assigned_names = re.findall(r"^(\w+):", items_text, re.MULTILINE)

    student_names = list(
        set(assigned_names + random.sample([s for s in all_students if s not in assigned_names], 4))
    )
    teacher_names = random.sample(all_teachers, 2)
    characters_so_far.update(student_names + teacher_names)

    character_hint = (
        f"\nUse ONLY characters from these lists:\n"
        f"Teachers: {', '.join(teacher_names)}\n"
        f"Students: {', '.join(student_names)}"
    )

    system_prompt = f"""
You are writing a funny, chaotic, Gen-Z-style school story set in a {class_name} class.
ONLY output ONE single line of dialogue or action PER message.
Do NOT include multiple characters per message.
Do NOT continue the scene — just one line at a time.
Use any student or teacher names appropriate to the scene.
Only include Micah if he's mentioned in the topic.
Format like: 'Name: line' or 'Name: *action*'.
""".strip()

    if "micah" in topic.lower():
        system_prompt += " " + MICAH_STUFF

    system_prompt += character_hint

    chat_history.clear()
    chat_history.append({"role": "system", "content": system_prompt})
    chat_history.append(
        {
            "role": "user",
            "content": (
                f"Start a funny school story about: {topic}. {items_text}\n"
                "Respond with only ONE line. Format like 'Name: line'."
            ),
        }
    )

    print("📡 Grok is thinking...")
    reply = api_chat(chat_history)
    chat_history.append({"role": "assistant", "content": reply})
    name, line = parse_line(reply)
    print(colorize(name, line))
    enqueue_tts(name, line) if name and line else None
    story_log.append(reply)
    extract_character(reply)


def continue_story(end_soon: bool = False) -> bool:
    """Generate the next line. Returns True if the story ended (wrap-up complete)."""
    global wrap_up_counter

    if end_soon:
        wrap_up_counter += 1
        user_prompt = (
            "Give ONE final short line to end the story. One character only. "
            "No scenes. Format like: 'Name: line'."
        )
    else:
        user_prompt = (
            "Continue with ONE short line of dialogue or action from ONE character only. "
            "No scenes. Format like: 'Name: line'."
        )

    memory_lines = "\n".join(
        entry["content"] for entry in chat_history[-6:] if entry["role"] == "assistant"
    )
    user_prompt += f"\n\nHere’s what’s happened so far:\n{memory_lines}"

    chat_history.append({"role": "user", "content": user_prompt})
    reply = api_chat(chat_history)
    chat_history.append({"role": "assistant", "content": reply})

    story_log.append(reply)
    name, line = parse_line(reply)
    print(colorize(name, line))
    if name and line:
        enqueue_tts(name, line)
    extract_character(reply)

    if wrap_up_counter >= 3:
        finalize_story()
        return True
    return False


def show_help() -> None:
    print(
        """
🆘 AVAILABLE COMMANDS:
  n / next       → Continue story
  stop           → Wrap up story
  exit           → Exit the app
  reset-key      → Clear your saved xAI API key (~/.xai_key)
  who            → List known characters so far
  recap          → Show the last 5 lines
  auto           → Toggle auto-next mode (3s delay)
  tts            → Toggle text-to-speech (TTS) mode
  say <line>     → Add a custom line to the story (format: 'Name: line')
  help           → Show this list
"""
    )


def prompt_nonempty(prompt: str) -> str:
    while True:
        try:
            value = input(prompt).strip()
        except EOFError:
            print("\nNo input — exiting.")
            sys.exit(0)
        if value.lower() == "exit":
            sys.exit(0)
        if value:
            return value
        print("  (Please enter something — empty input isn't valid here.)")


def main() -> None:
    global stop_triggered, auto_next, tts_enabled, wrap_up_counter, client, items_text

    print("🎬 WELCOME TO THE LIVE AI STORY CREATOR (xAI Grok) 🎬")
    print(
        "Choose a class (Math, PE, AVID, ELA, Science, Social Studies, Health, Band, Orchestra):"
    )
    class_name = prompt_nonempty("Class: ")
    topic = prompt_nonempty("What should the story be about?\nTopic: ")

    assign_items = (
        input("Would you like to assign items to any characters in the story? (yes/no): ")
        .strip()
        .lower()
    )
    items_text = ""
    if assign_items == "yes":
        print("Type character names and items like this: 'Micah: Raspberry Pi, Jetpack, Laser Pen'")
        print("Type 'done' when finished.")
        items = []
        while True:
            try:
                entry = input("Item assignment: ").strip()
            except EOFError:
                break
            if not entry:
                continue
            if entry.lower() == "done":
                break
            items.append(entry)
        if items:
            items_text = "\n\nHere are character item assignments to consider:\n" + "\n".join(items)

    api_key = load_api_key()
    if not api_key:
        sys.exit(1)

    client = create_client(api_key)
    print(f"\n📖 Starting story (model: {get_model()})...\n")
    start_story(class_name, topic)

    while True:
        if not os.path.exists(required_file):
            print("💥 CRITICAL ERROR: 'important.dbconfig' file was removed!")
            print("🧨 CHAOS DETECTED. PLEASE RESTORE THE FILE TO CONTINUE.")
            sys.exit(1)

        if auto_next:
            if not SKIP_BOOTSTRAP:
                time.sleep(3)
            if continue_story(end_soon=stop_triggered):
                sys.exit(0)
            continue

        try:
            raw_input = input(">> ").strip()
        except EOFError:
            print("\n👋 BYE! STORY CREATOR CLOSED.")
            break

        if not raw_input:
            continue

        user_input = raw_input.lower()

        if user_input in ("n", "next"):
            if continue_story(end_soon=stop_triggered):
                sys.exit(0)
        elif user_input == "stop":
            print("🛑 Ending story soon...")
            stop_triggered = True
            wrap_up_counter = 0
        elif user_input == "exit":
            print("👋 BYE! STORY CREATOR CLOSED.")
            break
        elif user_input == "reset-key":
            for path in (KEY_FILE, LEGACY_KEY_FILE):
                if os.path.exists(path):
                    os.remove(path)
            print("🔁 API key deleted. Restart the script to enter a new one.")
            sys.exit(0)
        elif user_input == "who":
            print("👥 Characters introduced so far:")
            print("  " + ", ".join(sorted(characters_so_far)))
        elif user_input == "recap":
            print("📝 Last 5 lines:")
            for line in story_log[-5:]:
                print("  " + line)
        elif user_input == "auto":
            auto_next = not auto_next
            print(f"🔄 Auto-next mode {'enabled' if auto_next else 'disabled'}")
        elif user_input == "help":
            show_help()
        elif user_input == "tts":
            tts_enabled = not tts_enabled
            print(f"🔊 TTS {'ENABLED' if tts_enabled else 'DISABLED'}")
        elif user_input.startswith("say "):
            manual_line = raw_input[4:].strip()
            if ":" not in manual_line:
                print("⚠️ Format must be like 'Name: line'")
                continue
            name, line = parse_line(manual_line)
            if name and line:
                chat_history.append(
                    {"role": "user", "content": f"Add this line to the story: {manual_line}"}
                )
                story_log.append(manual_line)
                print(f"📝 You added: {manual_line}")
                extract_character(manual_line)
                enqueue_tts(name, line)
        else:
            print("❓ Unknown command. Type 'help' for a list of options.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Stopped (Ctrl+C). Chaos can wait.")
        sys.exit(130)