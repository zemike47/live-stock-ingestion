
import asyncio
from copy import deepcopy
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.ingestion.stock_fetcher import StockFetcher


@pytest.fixture
def finnhub_quote():
    return {
        "c": 340.50,
        "d": -1.25,
        "dp": -0.365,
        "h": 345.00,
        "l": 338.00,
        "o": 342.00,
        "pc": 341.75,
        "t": 1798664400,
    }


class FakeFinnhubClient:

    def __init__(self, quote=None, error=None):
        self.quote = quote
        self.error = error
        self.requested_symbols = []
        self.closed = False

    async def get_quote(self, symbol):
        self.requested_symbols.append(symbol)

        if self.error:
            raise self.error

        return self.quote

    async def close(self):
        self.closed = True


def test_fetch_stock_returns_valid_quote(
    monkeypatch,
    finnhub_quote,
):
    client = FakeFinnhubClient(
        quote=finnhub_quote
    )

    monkeypatch.setattr(
        "app.ingestion.stock_fetcher.FinnhubClient",
        lambda: client,
    )

    fetcher = StockFetcher()

    result = asyncio.run(
        fetcher.fetch_stock("AAPL")
    )

    assert result["symbol"] == "AAPL"
    assert Decimal(result["price"]) == Decimal("340.50")
    assert Decimal(result["change"]) == Decimal("-1.25")
    assert result["timestamp"] == 1798664400


def test_fetch_stock_normalizes_symbol(
    monkeypatch,
    finnhub_quote,
):
    client = FakeFinnhubClient(
        quote=finnhub_quote
    )

    monkeypatch.setattr(
        "app.ingestion.stock_fetcher.FinnhubClient",
        lambda: client,
    )

    fetcher = StockFetcher()

    result = asyncio.run(
        fetcher.fetch_stock("aapl")
    )

    assert result["symbol"] == "AAPL"


def test_fetch_multiple_stocks(
    monkeypatch,
    finnhub_quote,
):
    client = FakeFinnhubClient(
        quote=finnhub_quote
    )

    monkeypatch.setattr(
        "app.ingestion.stock_fetcher.FinnhubClient",
        lambda: client,
    )

    fetcher = StockFetcher()

    results = asyncio.run(
        fetcher.fetch_stocks(["AAPL", "TSLA", "MSFT"])
    )

    assert len(results) == 3

    assert [stock["symbol"] for stock in results] == [
        "AAPL",
        "TSLA",
        "MSFT",
    ]

    assert client.requested_symbols == [
        "AAPL",
        "TSLA",
        "MSFT",
    ]


def test_fetch_stock_rejects_invalid_provider_data(
    monkeypatch,
    finnhub_quote,
):
    invalid_quote = deepcopy(finnhub_quote)
    invalid_quote["c"] = 0

    client = FakeFinnhubClient(
        quote=invalid_quote
    )

    monkeypatch.setattr(
        "app.ingestion.stock_fetcher.FinnhubClient",
        lambda: client,
    )

    fetcher = StockFetcher()

    with pytest.raises(ValidationError):
        asyncio.run(
            fetcher.fetch_stock("AAPL")
        )


def test_fetch_stock_propagates_provider_error(
    monkeypatch,
):
    client = FakeFinnhubClient(
        error=RuntimeError("Finnhub unavailable")
    )

    monkeypatch.setattr(
        "app.ingestion.stock_fetcher.FinnhubClient",
        lambda: client,
    )

    fetcher = StockFetcher()

    with pytest.raises(
        RuntimeError,
        match="Finnhub unavailable",
    ):
        asyncio.run(
            fetcher.fetch_stock("AAPL")
        )


def test_fetcher_closes_finnhub_client(
    monkeypatch,
    finnhub_quote,
):
    client = FakeFinnhubClient(
        quote=finnhub_quote
    )

    monkeypatch.setattr(
        "app.ingestion.stock_fetcher.FinnhubClient",
        lambda: client,
    )

    fetcher = StockFetcher()

    asyncio.run(fetcher.close())

    assert client.closed is True
