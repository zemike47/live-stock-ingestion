import asyncio

from app.processing.stock_consumer_service import StockConsumerService


async def main():
    service = StockConsumerService()
    await service.start()


if __name__ == "__main__":
    asyncio.run(main())
    
    