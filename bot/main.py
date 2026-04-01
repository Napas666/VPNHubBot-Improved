import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.strategy import FSMStrategy
from aiogram.enums import ParseMode
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from bot.handlers.user.main import user_router
from bot.handlers.admin.main import admin_router
from bot.database.models.main import create_all_table
from bot.database.importBD.import_BD import import_all
from bot.misc.commands import set_commands
from bot.misc.loop import loop
from bot.misc.nats_connect import connect_to_nats
from bot.misc.start_consumers import start_delayed_consumer
from bot.misc.util import CONFIG


async def start_bot():
    nc, js = await connect_to_nats(servers=CONFIG.nats_servers)
    dp = Dispatcher(
        storage=MemoryStorage(),
        fsm_strategy=FSMStrategy.USER_IN_CHAT
    )
    dp.include_routers(
        user_router,
        admin_router
    )
    await create_all_table()
    if CONFIG.import_bd:
        await import_all()
        logging.info('Import BD successfully -- OK')
        return
    scheduler = AsyncIOScheduler()
    bot = Bot(
        token=CONFIG.tg_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    await set_commands(bot)
    scheduler.add_job(
        loop,
        "interval",
        seconds=15,
        args=(bot,js, CONFIG.nats_remove_consumer_subject)
    )
    logging.getLogger('apscheduler.executors.default').setLevel(
        logging.WARNING
    )
    scheduler.start()

    try:
        await asyncio.gather(
            dp.start_polling(
                bot,
                js=js,
                remove_key_subject=CONFIG.nats_remove_consumer_subject
            ),
            start_delayed_consumer(
                nc=nc,
                js=js,
                bot=bot,
                subject=CONFIG.nats_remove_consumer_subject,
                stream=CONFIG.nats_remove_consumer_stream,
                durable_name=CONFIG.nats_remove_consumer_durable_name
            )
        )
    except Exception as e:
        logging.error(e)
    finally:
        await nc.close()
        logging.info('Connection to NATS closed')
