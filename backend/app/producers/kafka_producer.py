import json

from aiokafka import AIOKafkaProducer

from app.config import settings


class StockKafkaProducer:

    def __init__(self):
        self.producer = AIOKafkaProducer(
            bootstrap_servers=settings.kafka_bootstrap_servers,
            value_serializer=lambda value: json.dumps(value).encode("utf-8"),
            key_serializer=lambda key: key.encode("utf-8"),
        )

    async def start(self):
        await self.producer.start()

    async def publish(self, quote: dict):
        await self.producer.send_and_wait(
            topic="stock-prices",
            key=quote["symbol"],
            value=quote,
        )

    async def stop(self):
        await self.producer.stop()
        
        