from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from config import ADMIN_IDS

SMALL_CAPS_MAP = {
    "a": "ᴀ",
    "b": "ʙ",
    "c": "ᴄ",
    "d": "ᴅ",
    "e": "ᴇ",
    "f": "ꜰ",
    "g": "ɢ",
    "h": "ʜ",
    "i": "ɪ",
    "j": "ᴊ",
    "k": "ᴋ",
    "l": "ʟ",
    "m": "ᴍ",
    "n": "ɴ",
    "o": "ᴏ",
    "p": "ᴘ",
    "q": "ǫ",
    "r": "ʀ",
    "s": "ꜱ",
    "t": "ᴛ",
    "u": "ᴜ",
    "v": "ᴠ",
    "w": "ᴡ",
    "x": "x",
    "y": "ʏ",
    "z": "ᴢ",
}

# Shared in-memory state for guided setup via buttons: user_id -> {"step": ..., "source_id": ...}
USER_STATES: dict[int, dict] = {}


def sc(text: str) -> str:
    return "".join(SMALL_CAPS_MAP.get(ch.lower(), ch) for ch in text)


def is_authorized(user_id: int | None) -> bool:
    if not ADMIN_IDS:
        return True
    return user_id in ADMIN_IDS


def parse_chat_id(raw: str) -> int | None:
    raw = raw.strip()
    try:
        val = int(raw)
        if val > 0 and len(str(val)) >= 10 and not str(val).startswith("-100"):
            return int(f"-100{val}")
        return val
    except ValueError:
        return None


def start_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(sc("add mapping"), callback_data="menu_add"),
                InlineKeyboardButton(sc("view mappings"), callback_data="menu_list"),
            ],
            [
                InlineKeyboardButton(sc("remove target"), callback_data="menu_remove"),
                InlineKeyboardButton(sc("help & commands"), callback_data="menu_help"),
            ],
        ]
    )


def back_keyboard(callback_data: str = "menu_home") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton(sc("back to start"), callback_data=callback_data)]]
    )


def help_text() -> str:
    return (
        f"**{sc('auto forward bot commands')}**\n\n"
        f"1. `/add <source_id> <target_id>`\n"
        f"   {sc('link a target channel to a source channel')}.\n"
        f"   {sc('run /add again with the same source to attach more targets')}.\n\n"
        f"2. `/remove <source_id> <target_id>`\n"
        f"   {sc('remove a specific target channel from a source')}.\n\n"
        f"3. `/list`\n"
        f"   {sc('view all active source to target mappings')}.\n\n"
        f"4. `/cancel`\n"
        f"   {sc('cancel the current interactive setup step')}.\n\n"
        f"**{sc('note')}:** {sc('the bot must be admin in both source and target channels')}."
    )
  
