import asyncio
import logging
from aiohttp import web
from pyrogram import Client

from config import API_HASH, API_ID, BOT_TOKEN, PORT

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


async def start_health_server():
    async def healthcheck(_request):
        return web.Response(text="OK")

    web_app = web.Application()
    web_app.router.add_get("/", healthcheck)
    web_app.router.add_get("/health", healthcheck)

    runner = web.AppRunner(web_app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    logger.info("Health server listening on port %s", PORT)


async def main():
    app = Client(
        "auto_forward_bot",
        api_id=int(API_ID),
        api_hash=API_HASH,
        bot_token=BOT_TOKEN,
        plugins=dict(root="plugins"),
    )
    await start_health_server()
    await app.start()
    logger.info("Auto Forward Bot started with plugins")
    await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())
