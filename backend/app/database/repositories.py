from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.stock_price import StockPrice


class StockPriceRepository:

    @staticmethod
    def create(
        db: Session,
        symbol: str,
        price: float,
        source: str | None = None,
    ) -> StockPrice:
        stock_price = StockPrice(
            symbol=symbol.upper(),
            price=price,
            source=source,
        )

        db.add(stock_price)
        db.commit()
        db.refresh(stock_price)

        return stock_price

    @staticmethod
    def get_latest(
        db: Session,
        symbol: str,
    ) -> StockPrice | None:
        statement = (
            select(StockPrice)
            .where(StockPrice.symbol == symbol.upper())
            .order_by(StockPrice.recorded_at.desc())
            .limit(1)
        )

        return db.scalars(statement).first()

    @staticmethod
    def get_history(
        db: Session,
        symbol: str,
        limit: int = 100,
    ) -> list[StockPrice]:
        statement = (
            select(StockPrice)
            .where(StockPrice.symbol == symbol.upper())
            .order_by(StockPrice.recorded_at.desc())
            .limit(limit)
        )

        return list(db.scalars(statement).all())