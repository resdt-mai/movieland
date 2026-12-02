import asyncio
import logging
import signal

from bootstrap import CommandContainer, bootstrap_commands
from logger import setup_logging
from series.application.commands import FetchSeasonsCommand
from settings import Settings
from title.application.commands import FetchTitlesCommand
from video_source.application.commands import UpdateVideoSourcesCommand

logger = logging.getLogger(__name__)


async def run_cycle(commands: CommandContainer) -> None:
    logger.info("Cycle started")

    try:
        await commands.update_sources.execute(UpdateVideoSourcesCommand())
        logger.info("Provider sync finished")
    except Exception:
        logger.exception("Provider sync failed")

    try:
        await commands.fetch_titles.execute(FetchTitlesCommand())
        logger.info("Title mapping finished")
    except Exception:
        logger.exception("Title mapping failed")

    try:
        await commands.fetch_seasons.execute(FetchSeasonsCommand())
        logger.info("Season mapping finished")
    except Exception:
        logger.exception("Season mapping failed")

    logger.info("Cycle finished")


async def run_forever(commands: CommandContainer, interval_seconds: float) -> None:
    while True:
        await run_cycle(commands)
        await asyncio.sleep(interval_seconds)


async def main() -> None:
    settings = Settings()
    setup_logging(settings.log_level)

    loop = asyncio.get_running_loop()
    main_task = asyncio.current_task()
    assert main_task is not None
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, main_task.cancel)

    try:
        async with bootstrap_commands(settings) as commands:
            await run_forever(commands, settings.scheduler_interval.total_seconds())
    except asyncio.CancelledError:
        logger.info("Scheduler stopped")


if __name__ == "__main__":
    asyncio.run(main())
