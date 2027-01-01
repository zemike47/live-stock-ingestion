
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.ingestion.schemas import StockQuote


@pytest.fixture
def valid_quote_data():
    return {
        "symbol": "AAPL",
        "price": "340.50",
        "change": "-1.25",
        "percentage_change": "-0.365",
        "high": "345.00",
        "low": "338.00",
        "open": "342.00",
        "previous_close": "341.75",
        "timestamp": 1798664400,
    }


def test_valid_stock_quote_is_accepted(valid_quote_data):
    quote = StockQuote(**valid_quote_data)

    assert quote.symbol == "AAPL"
    assert quote.price == Decimal("340.50")
    assert quote.timestamp == 1798664400


def test_stock_symbol_is_normalized(valid_quote_data):
    valid_quote_data["symbol"] = "  aapl  "

    quote = StockQuote(**valid_quote_data)

    assert quote.symbol == "AAPL"


def test_empty_symbol_is_rejected(valid_quote_data):
    valid_quote_data["symbol"] = "   "

    with pytest.raises(ValidationError):
        StockQuote(**valid_quote_data)


@pytest.mark.parametrize(
    "field",
    ["price", "high", "low", "open", "previous_close"],
)
@pytest.mark.parametrize("invalid_value", ["0", "-10"])
def test_non_positive_prices_are_rejected(
    valid_quote_data,
    field,
    invalid_value,
):
    valid_quote_data[field] = invalid_value

    with pytest.raises(ValidationError):
        StockQuote(**valid_quote_data)


def test_high_cannot_be_lower_than_low(valid_quote_data):
    valid_quote_data["high"] = "330.00"
    valid_quote_data["low"] = "340.00"

    with pytest.raises(ValidationError):
        StockQuote(**valid_quote_data)


@pytest.mark.parametrize("timestamp", [0, -1])
def test_invalid_timestamp_is_rejected(valid_quote_data, timestamp):
    valid_quote_data["timestamp"] = timestamp

    with pytest.raises(ValidationError):
        StockQuote(**valid_quote_data)
