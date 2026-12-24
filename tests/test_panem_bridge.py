import asyncio
import os

os.environ.setdefault("BOT_TOKEN", "x")
from aiohttp import web

from bot import config
from bot.utils import panem_bridge


async def _serve(status, payload):
    seen = []

    async def handler(request):
        seen.append((request.headers.get("X-Internal-Key"), await request.json(), request.path))
        return web.json_response(payload, status=status)

    app = web.Application()
    app.router.add_post("/internal/bridge/{g}/{u}/panars", handler)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 0)
    await site.start()
    port = site._server.sockets[0].getsockname()[1]
    config.PANEM_NETWORK_URL, config.PANEM_NETWORK_API_KEY = f"http://127.0.0.1:{port}", "k"
    return runner, seen


def test_statuses_and_request_shape():
    async def run():
        for status, payload, expect in [
            (200, {"panars": 9}, panem_bridge.APPLIED),
            (409, {"panars": 3}, panem_bridge.INSUFFICIENT),
            (404, {}, panem_bridge.NO_CITIZEN),
        ]:
            runner, seen = await _serve(status, payload)
            r = await panem_bridge.transfer(1, 2, "t", -5)
            assert r.status == expect
            assert seen[0] == ("k", {"transferId": "t", "amount": -5}, "/internal/bridge/1/2/panars")
            await runner.cleanup()

    asyncio.run(run())


def test_unreachable_is_unknown(monkeypatch):
    monkeypatch.setattr(panem_bridge, "_RETRIES", 1)
    config.PANEM_NETWORK_URL, config.PANEM_NETWORK_API_KEY = "http://127.0.0.1:1", "k"
    assert asyncio.run(panem_bridge.transfer(1, 2, "t", 5)).status == panem_bridge.UNKNOWN
