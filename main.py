import asyncio
import logging
import signal

from bot.config import get_config
from bot.handler import handle_update
from bot.max_client import MaxBotClient
from bot.telegram_forwarder import TelegramForwarder

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


async def poll_max(
    max_client: MaxBotClient,
    forwarder: TelegramForwarder,
) -> None:
    """Long-poll the Max Bot API and forward every message to Telegram."""
    marker: int | None = None

    while True:
        try:
            data = await max_client.get_updates(marker=marker)
            updates = data.get("updates", [])
            marker = data.get("marker", marker)

            for update in updates:
                await handle_update(update, forwarder)

        except asyncio.CancelledError:
            logger.info("Polling cancelled")
            break
        except Exception:
            logger.exception("Error during polling, retrying in 5 seconds")
            await asyncio.sleep(5)


async def main() -> None:
    config = get_config()

    max_client = MaxBotClient(token=config["max_bot_token"])
    forwarder = TelegramForwarder(
        token=config["telegram_bot_token"],
        chat_id=config["telegram_chat_id"],
    )

    await max_client.start()
    await forwarder.start()

    try:
        me = await max_client.get_me()
        logger.info("Max bot started: %s", me.get("name", "unknown"))
    except Exception:
        logger.exception("Failed to connect to Max Bot API")
        await max_client.close()
        await forwarder.close()
        return

    logger.info("Forwarding messages to Telegram chat %s", config["telegram_chat_id"])

    loop = asyncio.get_running_loop()
    stop_event = asyncio.Event()

    def _signal_handler() -> None:
        logger.info("Received shutdown signal")
        stop_event.set()

    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, _signal_handler)

    poll_task = asyncio.create_task(poll_max(max_client, forwarder))

    await stop_event.wait()
    poll_task.cancel()

    try:
        await poll_task
    except asyncio.CancelledError:
        pass

    await max_client.close()
    await forwarder.close()
    logger.info("Bot stopped")


if __name__ == "__main__":
    asyncio.run(main())
