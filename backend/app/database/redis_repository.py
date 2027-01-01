
import json

from app.database.redis_connection import redis_client


class LatestStockPriceRepository:

    @staticmethod
    async def save(quote: dict):
        symbol = quote["symbol"].upper()
        serialized_quote = json.dumps(quote)

        # Save the latest quote
        await redis_client.set(
            f"stock:{symbol}",
            serialized_quote,
        )

        # Broadcast the quote to subscribers
        await redis_client.publish(
            "stock-prices",
            serialized_quote,
        )

    @staticmethod
    async def get_latest(symbol: str) -> dict | None:
        value = await redis_client.get(
            f"stock:{symbol.upper()}"
        )

        if value is None:
            return None

        return json.loads(value)
