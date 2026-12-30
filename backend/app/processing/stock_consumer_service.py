
import asyncio

from app.consumers.kafka_consumer import StockKafkaConsumer
from app.processing.stock_price_processor import StockPriceProcessor


class StockConsumerService:

    def __init__(self):
        self.consumer = StockKafkaConsumer()
        self.processor = StockPriceProcessor()

    async def start(self):
        await self.consumer.start()

        try:
            async for quote in self.consumer.consume():
                # self.processor.process(quote)
                await self.processor.process(quote)
                await self.consumer.commit()

        except asyncio.CancelledError:
            print("Consumer shutdown requested.")

        finally:
            await self.consumer.stop()
            print("Kafka consumer stopped.")
