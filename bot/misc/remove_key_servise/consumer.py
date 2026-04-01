import json
import logging

from aiogram import Bot

from nats.aio.client import Client
from nats.aio.msg import Msg
from nats.js import JetStreamContext
from sqlalchemy.ext.asyncio import async_sessionmaker

from bot.database.methods.get import get_server_id
from bot.misc.VPN.ServerManager import ServerManager
from bot.misc.remove_key_servise.remove_task import TaskRemove
from bot.misc.util import CONFIG

logger = logging.getLogger(__name__)

class RemoveKeyConsumer:
    def __init__(
        self,
        nc: Client,
        js: JetStreamContext,
        bot: Bot,
        subject: str,
        stream: str,
        durable_name: str
    ) -> None:
        self.nc = nc
        self.js = js
        self.bot = bot
        self.subject = subject
        self.stream = stream
        self.durable_name = durable_name

    async def start(self) -> None:
        self.stream_sub = await self.js.subscribe(
            subject=self.subject,
            stream=self.stream,
            cb=self.on_message,
            durable=self.durable_name,
            manual_ack=True
        )

    async def on_message(self, msg: Msg):
        data = json.loads(msg.data.decode())
        task = TaskRemove(**data)
        server = await get_server_id(task.server_id)
        if server is None:
            logger.info(
                f'The server where the key {task.name_key} '
                f'should have been deleted was not found'
            )
            await msg.ack()
            return
        try:
            server_manager = ServerManager(server)
            await server_manager.login()
            if await server_manager.delete_client(task.name_key):
                logger.info(
                    f'The key {task.name_key} '
                    f'deleted from the server id {server.id}'
                )
                await msg.ack()
            else:
                raise ConnectionError()
        except Exception as e:
            logger.error(
                f"Not delete the key {task.name_key} "
                f"from the server id {server.id} "
                f"Next attempt in {CONFIG.delay_remove_key} seconds"
            )
            logger.error(e)
            await msg.nak(delay=CONFIG.delay_remove_key)

    async def unsubscribe(self) -> None:
        if self.stream_sub:
            await self.stream_sub.unsubscribe()
            logger.info('Consumer unsubscribed')