
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field, field_validator, model_validator


PositivePrice = Annotated[Decimal, Field(gt=0)]


class StockQuote(BaseModel):
    symbol: str
    price: PositivePrice
    change: Decimal
    percentage_change: Decimal
    high: PositivePrice
    low: PositivePrice
    open: PositivePrice
    previous_close: PositivePrice
    timestamp: Annotated[int, Field(gt=0)]

    @field_validator("symbol")
    @classmethod
    def normalize_symbol(cls, value: str) -> str:
        value = value.strip().upper()

        if not value:
            raise ValueError("Stock symbol cannot be empty")

        return value

    @model_validator(mode="after")
    def validate_high_and_low(self):
        if self.high < self.low:
            raise ValueError("High price cannot be lower than low price")

        return self
