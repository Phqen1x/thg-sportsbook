"""Client for the Panem Network bot's internal Panars bridge API (same host, same Discord server).

Every call carries a caller-chosen ``transfer_id``; the Panem Network side records it, so retrying a call
whose answer was lost never moves Panars twice. Configure with PANEM_NETWORK_URL (e.g. http://127.0.0.1:5271)
and PANEM_NETWORK_API_KEY (the bot's InternalApiKey). When either is unset the bridge is off and
/deposit and /withdraw fall back to the manual admin-request flow.
"""
from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass

import aiohttp

from bot import config

log = logging.getLogger("capitol.panem_bridge")

# Outcomes
APPLIED = "applied"            # Panars moved (or this transfer_id had already moved them)
INSUFFICIENT = "insufficient"  # debit refused: not enough Panars
NO_CITIZEN = "no_citizen"      # no Panem Network profile for this member
UNKNOWN = "unknown"            # could not confirm (network/server error) - state of the transfer is unknown

_RETRIES = 3


@dataclass(frozen=True)
class BridgeResult:
    status: str
    panars: int = 0


def enabled() -> bool:
    return bool(config.PANEM_NETWORK_URL and config.PANEM_NETWORK_API_KEY)


async def transfer(guild_id: int, user_id: int, transfer_id: str, delta: int) -> BridgeResult:
    """Credit (delta > 0) or debit (delta < 0) the member's Panars. Retries with the same transfer_id on
    transient failures; returns UNKNOWN if it still can't be confirmed."""
    url = f"{config.PANEM_NETWORK_URL.rstrip('/')}/internal/bridge/{guild_id}/{user_id}/panars"
    headers = {"X-Internal-Key": config.PANEM_NETWORK_API_KEY}
    body = {"transferId": transfer_id, "amount": delta}
    for attempt in range(_RETRIES):
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as http:
                async with http.post(url, json=body, headers=headers) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        return BridgeResult(APPLIED, int(data.get("panars", 0)))
                    if resp.status == 409:
                        data = await resp.json()
                        return BridgeResult(INSUFFICIENT, int(data.get("panars", 0)))
                    if resp.status == 404:
                        return BridgeResult(NO_CITIZEN)
                    log.warning("Panem Network bridge HTTP %s for %s", resp.status, transfer_id)
        except (aiohttp.ClientError, asyncio.TimeoutError) as exc:
            log.warning("Panem Network bridge error for %s: %r", transfer_id, exc)
        await asyncio.sleep(0.5 * (attempt + 1))
    return BridgeResult(UNKNOWN)
