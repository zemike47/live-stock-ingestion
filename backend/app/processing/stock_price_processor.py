from app.database.connection import SessionLocal
from app.database.repositories import StockPriceRepository
from app.database.redis_repository import LatestStockPriceRepository


class StockPriceProcessor:

    async def process(self, quote: dict):
        db = SessionLocal()

        try:
            stock_price = StockPriceRepository.create(
                db=db,
                symbol=quote["symbol"],
                price=quote["price"],
                source="finnhub",
            )

            await LatestStockPriceRepository.save(quote)

            print(
                f"Saved to PostgreSQL: "
                f"{stock_price.symbol} - ${stock_price.price}"
            )

            print(
                f"Updated Redis: {quote['symbol']}"
            )

            return stock_price

        finally:
            db.close()