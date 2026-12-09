from pyrogram import Client, filters
from pyrogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from utils import (
    USER_STATES,
    back_keyboard,
    help_text,
    is_authorized,
    sc,
    start_keyboard,
)


@Client.on_message(filters.command("start") & filters.private)
async def start_cmd(_, message: Message):
    uid = message.from_user.id if message.from_user else None
    if not is_authorized(uid):
        await message.reply_text(sc("you are not authorized to use this bot."))
        return

    text = (
        f"**{sc('auto forward bot active')}**\n\n"
        f"{sc('whenever a post arrives in a mapped source channel, it is automatically forwarded to all linked target channels')}.\n\n"
        f"{sc('you can link multiple target channels to one source and configure separate mappings for multiple source channels')}.\n\n"
        f"{sc('choose an option below to get started')}:"
    )
    await message.reply_text(text, reply_markup=start_keyboard())


@Client.on_message(filters.command("cancel") & filters.private)
async def cancel_cmd(_, message: Message):
    uid = message.from_user.id if message.from_user else 0
    if uid in USER_STATES:
        del USER_STATES[uid]
        await message.reply_text(sc("current setup process cancelled."))
    else:
        await message.reply_text(sc("no active setup process found."))


@Client.on_callback_query(filters.regex("^menu_(home|help)$"))
async def start_menu_callbacks(_, query: CallbackQuery):
    uid = query.from_user.id if query.from_user else 0
    if not is_authorized(uid):
        await query.answer(sc("not authorized"), show_alert=True)
        return

    data = query.data or ""
    await query.answer()

    if data == "menu_home":
        USER_STATES.pop(uid, None)
        await query.message.edit_text(
            f"**{sc('auto forward bot menu')}**\n\n{sc('select an option below')}:",
            reply_markup=start_keyboard(),
        )

    elif data == "menu_help":
        await query.message.edit_text(
            help_text(),
            reply_markup=back_keyboard("menu_home"),
        )
