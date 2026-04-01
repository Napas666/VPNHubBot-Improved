import logging

from bot.misc.VPN.Xui.Vless import Vless
from bot.misc.VPN.Xui.Shadowsocks import Shadowsocks
from bot.misc.VPN.Outline import Outline

log = logging.getLogger(__name__)


class ServerManager:
    VPN_TYPES = {0: Outline, 1: Vless, 2: Shadowsocks}

    def __init__(self, server):
        try:
            self.client = self.VPN_TYPES.get(server.type_vpn)(server)
        except Exception as e:
            log.error(e)

    async def login(self):
        await self.client.login()

    async def get_all_user(self):
        try:
            return await self.client.get_all_user_server()
        except Exception as e:
            log.error(e)

    async def get_user(self, name):
        try:
            return await self.client.get_client(str(name))
        except Exception as e:
            log.error(e)

    async def add_client(self, name):
        try:
            name_key = str(name) + self.client.POST_FIX
            return await self.client.add_client(str(name_key))
        except Exception as e:
            log.error(e)

    async def delete_client(self, name):
        try:
            name_key = str(name) + self.client.POST_FIX
            await self.client.delete_client(str(name_key))
            return True
        except Exception as e:
            log.error(e)
            return False

    async def get_key(self, name, name_key):
        try:
            name_key_server = str(name) + self.client.POST_FIX
            return await self.client.get_key_user(
                str(name_key_server), str(name_key)
            )
        except Exception as e:
            log.error(e)
