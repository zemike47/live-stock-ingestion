
import asyncio

from app.ingestion.finnhub_client import FinnhubClient
from app.ingestion.schemas import StockQuote


class StockFetcher:

    def __init__(self):
        self.client = FinnhubClient()

    async def fetch_stock(self, symbol: str) -> dict:
        quote = await self.client.get_quote(symbol)

        validated_quote = StockQuote(
            symbol=symbol,
            price=quote["c"],
            change=quote["d"],
            percentage_change=quote["dp"],
            high=quote["h"],
            low=quote["l"],
            open=quote["o"],
            previous_close=quote["pc"],
            timestamp=quote["t"],
        )

        return validated_quote.model_dump(mode="json")

    async def fetch_stocks(self, symbols: list[str]) -> list[dict]:
        results = await asyncio.gather(
            *(self.fetch_stock(symbol) for symbol in symbols)
        )

        return results

    async def close(self):
        await self.client.close()
