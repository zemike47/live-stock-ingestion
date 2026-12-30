
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class StockPriceCreate(BaseModel):
    symbol: str
    price: Decimal
    source: str | None = None


class StockPriceResponse(BaseModel):
    id: int
    symbol: str
    price: Decimal
    recorded_at: datetime
    source: str | None

    model_config = ConfigDict(from_attributes=True)


class StockQuoteResponse(BaseModel):
    symbol: str
    price: Decimal
    change: Decimal
    percentage_change: Decimal
    high: Decimal
    low: Decimal
    open: Decimal
    previous_close: Decimal
    timestamp: int
