import json

from app.database.redis_connection import redis_client


class LatestStockPriceRepository:

    @staticmethod
    async def save(quote: dict):
        symbol = quote["symbol"].upper()

        await redis_client.set(
            f"stock:{symbol}",
            json.dumps(quote),
        )

    @staticmethod
    async def get_latest(symbol: str) -> dict | None:
        value = await redis_client.get(
            f"stock:{symbol.upper()}"
        )

        if value is None:
            return None

        return json.loads(value)