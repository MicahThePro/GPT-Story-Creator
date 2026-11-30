SYSTEM_PROMPT = """You write chaotic, hilarious Gen-Z school scenes for a terminal story game.

Rules:
- One line of story per response (no numbering, no bullet lists).
- Format dialogue like: Name: "dialogue here"
- Mix teachers and students; use Gen-Z slang naturally (rizz, slay, delulu, no cap, etc.) but keep it readable.
- Stay in the chosen class subject and story topic.
- Be surprising and funny; escalate absurdity slowly.
- If the user gave characters with items, weave those items in when it fits.
- Never break the fourth wall or mention AI.
- Do not repeat the previous line verbatim.
- Keep each line under 280 characters when possible.
"""


def build_scene_context(
    subject: str,
    topic: str,
    characters: list[tuple[str, str | None]],
    story_so_far: list[str],
) -> str:
    char_lines = []
    for name, item in characters:
        if item:
            char_lines.append(f"- {name} (has: {item})")
        else:
            char_lines.append(f"- {name}")

    chars_block = "\n".join(char_lines) if char_lines else "- (random classmates — invent names)"

    history = "\n".join(story_so_far[-12:]) if story_so_far else "(story just started)"

    return (
        f"Class subject: {subject}\n"
        f"Story topic / vibe: {topic}\n"
        f"Characters in the scene:\n{chars_block}\n\n"
        f"Story so far:\n{history}\n\n"
        "Write the very next single line of the scene."
    )