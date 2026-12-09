from pyrogram import Client, filters
from pyrogram.types import Message


@Client.on_message(filters.command("start"))
async def debug_start(_, message: Message):
    await message.reply_text("Test start reply aa raha hai!")
  
