import asyncio
import logging
from pyrogram import Client, filters
from pyrogram.errors import FloodWait, RPCError
from pyrogram.types import Message

from database import db

logger = logging.getLogger(__name__)


@Client.on_message(filters.channel)
async def auto_forward_channel_post(_, message: Message):
    source_id = message.chat.id
    targets = await db.get_targets(source_id)
    if not targets:
        return

    for target_id in targets:
        try:
            await message.forward(chat_id=target_id)
            await asyncio.sleep(0.3)
        except FloodWait as e:
            logger.warning("FloodWait %s seconds for target %s", e.value, target_id)
            await asyncio.sleep(e.value + 1)
            try:
                await message.forward(chat_id=target_id)
            except RPCError as retry_err:
                logger.error("Retry failed for %s: %s", target_id, retry_err)
        except RPCError as err:
            logger.error("Failed to forward from %s to %s: %s", source_id, target_id, err)
