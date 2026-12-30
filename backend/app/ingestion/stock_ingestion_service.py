from app.ingestion.stock_fetcher import StockFetcher
from app.producers.kafka_producer import StockKafkaProducer


class StockIngestionService:

    def __init__(self):
        self.fetcher = StockFetcher()
        self.producer = StockKafkaProducer()

    async def start(self):
        await self.producer.start()

    async def ingest_stocks(self, symbols: list[str]):
        quotes = await self.fetcher.fetch_stocks(symbols)

        for quote in quotes:
            await self.producer.publish(quote)

        return quotes

    async def stop(self):
        await self.fetcher.close()
        await self.producer.stop()