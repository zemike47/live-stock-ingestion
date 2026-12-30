import asyncio

from app.ingestion.stock_scheduler import StockScheduler


async def main():
    scheduler = StockScheduler()
    await scheduler.start()


if __name__ == "__main__":
    asyncio.run(main())