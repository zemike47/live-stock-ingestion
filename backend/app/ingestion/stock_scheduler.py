
import asyncio

from app.ingestion.stock_ingestion_service import StockIngestionService


class StockScheduler:

    def __init__(self):
        self.ingestion_service = StockIngestionService()
        self.symbols = ["AAPL", "TSLA", "MSFT"]
        self.interval = 10

    async def start(self):
        await self.ingestion_service.start()

        print("Stock scheduler started.")

        try:
            while True:
                print("Fetching stock prices...")

                quotes = await self.ingestion_service.ingest_stocks(
                    self.symbols
                )

                for quote in quotes:
                    print(
                        f"Published: {quote['symbol']} - ${quote['price']}"
                    )

                await asyncio.sleep(self.interval)

        finally:
            await self.ingestion_service.stop()
            print("Stock scheduler stopped.")
