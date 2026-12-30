
import json

from aiokafka import AIOKafkaConsumer

from app.config import settings


class StockKafkaConsumer:

    def __init__(self):
        self.consumer = AIOKafkaConsumer(
            "stock-prices",
            bootstrap_servers=settings.kafka_bootstrap_servers,
            group_id="stock-price-consumer-group",
            auto_offset_reset="earliest",
            enable_auto_commit=False,
            value_deserializer=lambda value: json.loads(
                value.decode("utf-8")
            ),
        )

    async def start(self):
        await self.consumer.start()

    async def consume(self):
        async for message in self.consumer:
            quote = message.value

            print(
                f"Received: {quote['symbol']} - ${quote['price']}"
            )

            yield quote

    async def commit(self):
        await self.consumer.commit()

    async def stop(self):
        await self.consumer.stop()
