from pyrogram import Client, filters
from pyrogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from database import db
from utils import (
    USER_STATES,
    back_keyboard,
    is_authorized,
    parse_chat_id,
    sc,
    start_keyboard,
)


@Client.on_callback_query(filters.regex("^menu_(add|remove|list)$"))
async def mapping_menu_callbacks(_, query: CallbackQuery):
    uid = query.from_user.id if query.from_user else 0
    if not is_authorized(uid):
        await query.answer(sc("not authorized"), show_alert=True)
        return

    data = query.data or ""
    await query.answer()

    if data == "menu_list":
        mappings = await db.get_all_mappings()
        if not mappings:
            msg = sc("no channel mappings saved yet.")
        else:
            lines = [f"**{sc('saved channel mappings')}**\n"]
            for idx, item in enumerate(mappings, start=1):
                src = item["source_id"]
                targets = item.get("targets", [])
                t_str = ", ".join(f"`{t}`" for t in targets) if targets else sc("none")
                lines.append(
                    f"{idx}. **{sc('source')}:** `{src}`\n"
                    f"   **{sc('targets')}:** {t_str}\n"
                )
            msg = "\n".join(lines)

        await query.message.edit_text(
            msg,
            reply_markup=back_keyboard("menu_home"),
        )

    elif data == "menu_add":
        USER_STATES[uid] = {"step": "awaiting_source_add"}
        await query.message.edit_text(
            f"**{sc('add channel mapping')}**\n\n"
            f"{sc('send the source channel id')} (e.g., `-1001234567890`).\n"
            f"{sc('send /cancel to abort')}.",
            reply_markup=InlineKeyboardMarkup(
                [[InlineKeyboardButton(sc("cancel"), callback_data="menu_home")]]
            ),
        )

    elif data == "menu_remove":
        USER_STATES[uid] = {"step": "awaiting_source_remove"}
        await query.message.edit_text(
            f"**{sc('remove target channel')}**\n\n"
            f"{sc('send the source channel id')} (e.g., `-1001234567890`).\n"
            f"{sc('send /cancel to abort')}.",
            reply_markup=InlineKeyboardMarkup(
                [[InlineKeyboardButton(sc("cancel"), callback_data="menu_home")]]
            ),
        )


@Client.on_message(filters.command("add") & filters.private)
async def add_cmd(_, message: Message):
    uid = message.from_user.id if message.from_user else None
    if not is_authorized(uid):
        return

    parts = message.text.split()
    if len(parts) != 3:
        await message.reply_text(sc("usage: /add <source_channel_id> <target_channel_id>"))
        return

    src_id = parse_chat_id(parts[1])
    tgt_id = parse_chat_id(parts[2])
    if not src_id or not tgt_id:
        await message.reply_text(sc("please provide valid numeric channel ids (e.g., -1001234567890)."))
        return

    await db.add_target(src_id, tgt_id)
    targets = await db.get_targets(src_id)
    await message.reply_text(
        f"**{sc('mapping added')}**\n"
        f"**{sc('source')}:** `{src_id}`\n"
        f"**{sc('current targets')}:** `{targets}`"
    )


@Client.on_message(filters.command("remove") & filters.private)
async def remove_cmd(_, message: Message):
    uid = message.from_user.id if message.from_user else None
    if not is_authorized(uid):
        return

    parts = message.text.split()
    if len(parts) != 3:
        await message.reply_text(sc("usage: /remove <source_channel_id> <target_channel_id>"))
        return

    src_id = parse_chat_id(parts[1])
    tgt_id = parse_chat_id(parts[2])
    if not src_id or not tgt_id:
        await message.reply_text(sc("please provide valid numeric channel ids."))
        return

    removed = await db.remove_target(src_id, tgt_id)
    if removed:
        await message.reply_text(
            f"{sc('removed target')} `{tgt_id}` {sc('from source')} `{src_id}`."
        )
    else:
        await message.reply_text(sc("no matching mapping found."))


@Client.on_message(filters.command("list") & filters.private)
async def list_cmd(_, message: Message):
    uid = message.from_user.id if message.from_user else None
    if not is_authorized(uid):
        return

    mappings = await db.get_all_mappings()
    if not mappings:
        await message.reply_text(sc("no mappings saved yet."))
        return

    lines = [f"**{sc('active mappings')}:**\n"]
    for m in mappings:
        lines.append(
            f"**{sc('source')}:** `{m['source_id']}` -> **{sc('targets')}:** `{m.get('targets', [])}`"
        )
    await message.reply_text("\n".join(lines))


@Client.on_message(filters.private & filters.text & ~filters.command([]))
async def guided_flow_handler(_, message: Message):
    uid = message.from_user.id if message.from_user else 0
    state = USER_STATES.get(uid)
    if not state:
        return

    step = state.get("step")
    parsed_id = parse_chat_id(message.text)

    if not parsed_id:
        await message.reply_text(
            sc("please send a valid channel id (e.g., -1001234567890) or /cancel.")
        )
        return

    if step == "awaiting_source_add":
        USER_STATES[uid] = {"step": "awaiting_target_add", "source_id": parsed_id}
        await message.reply_text(
            f"{sc('source set to')} `{parsed_id}`.\n"
            f"{sc('now send the target channel id')}:"
        )

    elif step == "awaiting_target_add":
        src_id = state["source_id"]
        await db.add_target(src_id, parsed_id)
        del USER_STATES[uid]
        targets = await db.get_targets(src_id)
        await message.reply_text(
            f"**{sc('mapping saved')}**\n"
            f"**{sc('source')}:** `{src_id}`\n"
            f"**{sc('targets')}:** `{targets}`",
            reply_markup=start_keyboard(),
        )

    elif step == "awaiting_source_remove":
        USER_STATES[uid] = {"step": "awaiting_target_remove", "source_id": parsed_id}
        targets = await db.get_targets(parsed_id)
        await message.reply_text(
            f"{sc('current targets for source')} `{parsed_id}`: `{targets}`\n"
            f"{sc('send the target channel id to remove')}:"
        )

    elif step == "awaiting_target_remove":
        src_id = state["source_id"]
        removed = await db.remove_target(src_id, parsed_id)
        del USER_STATES[uid]
        if removed:
            await message.reply_text(
                f"{sc('target')} `{parsed_id}` {sc('removed from source')} `{src_id}`.",
                reply_markup=start_keyboard(),
            )
        else:
            await message.reply_text(
                sc("this target was not linked to the source channel."),
                reply_markup=start_keyboard(),
            )
