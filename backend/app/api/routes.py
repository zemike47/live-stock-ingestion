from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.database.repositories import StockPriceRepository
from app.api.schemas import StockPriceCreate, StockPriceResponse

router = APIRouter(prefix="/stocks", tags=["Stocks"])

DatabaseSession = Annotated[Session, Depends(get_db)]


@router.post("/prices", response_model=StockPriceResponse)
def create_stock_price(
    data: StockPriceCreate,
    db: DatabaseSession,
):
    return StockPriceRepository.create(
        db=db,
        symbol=data.symbol,
        price=data.price,
        source=data.source,
    )


@router.get("/{symbol}/latest", response_model=StockPriceResponse)
def get_latest_stock_price(
    symbol: str,
    db: DatabaseSession,
):
    stock_price = StockPriceRepository.get_latest(db, symbol)

    if stock_price is None:
        raise HTTPException(
            status_code=404,
            detail=f"No price found for {symbol}",
        )

    return stock_price


@router.get("/{symbol}/history", response_model=list[StockPriceResponse])
def get_stock_price_history(
    symbol: str,
    db: DatabaseSession,
):
    return StockPriceRepository.get_history(db, symbol)