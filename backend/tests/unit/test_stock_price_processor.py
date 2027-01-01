
import asyncio
from decimal import Decimal
from types import SimpleNamespace

import pytest

from app.database.redis_repository import LatestStockPriceRepository
from app.database.repositories import StockPriceRepository
from app.processing.stock_price_processor import StockPriceProcessor


@pytest.fixture
def quote():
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


class FakeDatabaseSession:

    def __init__(self):
        self.closed = False

    def close(self):
        self.closed = True


def test_process_saves_to_postgres_and_redis(
    monkeypatch,
    quote,
):
    db = FakeDatabaseSession()
    calls = {}

    saved_record = SimpleNamespace(
        symbol="AAPL",
        price=Decimal("340.50"),
    )

    monkeypatch.setattr(
        "app.processing.stock_price_processor.SessionLocal",
        lambda: db,
    )

    def fake_create(db, symbol, price, source):
        calls["postgres"] = {
            "symbol": symbol,
            "price": price,
            "source": source,
        }
        return saved_record

    async def fake_save(received_quote):
        calls["redis"] = received_quote

    monkeypatch.setattr(
        StockPriceRepository,
        "create",
        fake_create,
    )

    monkeypatch.setattr(
        LatestStockPriceRepository,
        "save",
        fake_save,
    )

    processor = StockPriceProcessor()

    result = asyncio.run(processor.process(quote))

    assert result == saved_record

    assert calls["postgres"]["symbol"] == "AAPL"
    assert calls["postgres"]["source"] == "finnhub"
    assert calls["redis"] == quote

    assert db.closed is True


def test_redis_is_not_updated_if_postgres_fails(
    monkeypatch,
    quote,
):
    db = FakeDatabaseSession()
    redis_called = False

    monkeypatch.setattr(
        "app.processing.stock_price_processor.SessionLocal",
        lambda: db,
    )

    def fake_create(db, symbol, price, source):
        raise RuntimeError("PostgreSQL unavailable")

    async def fake_save(received_quote):
        nonlocal redis_called
        redis_called = True

    monkeypatch.setattr(
        StockPriceRepository,
        "create",
        fake_create,
    )

    monkeypatch.setattr(
        LatestStockPriceRepository,
        "save",
        fake_save,
    )

    processor = StockPriceProcessor()

    with pytest.raises(
        RuntimeError,
        match="PostgreSQL unavailable",
    ):
        asyncio.run(processor.process(quote))

    assert redis_called is False
    assert db.closed is True


def test_database_session_closes_if_redis_fails(
    monkeypatch,
    quote,
):
    db = FakeDatabaseSession()

    monkeypatch.setattr(
        "app.processing.stock_price_processor.SessionLocal",
        lambda: db,
    )

    monkeypatch.setattr(
        StockPriceRepository,
        "create",
        lambda **kwargs: SimpleNamespace(
            symbol="AAPL",
            price=Decimal("340.50"),
        ),
    )

    async def fake_save(received_quote):
        raise RuntimeError("Redis unavailable")

    monkeypatch.setattr(
        LatestStockPriceRepository,
        "save",
        fake_save,
    )

    processor = StockPriceProcessor()

    with pytest.raises(
        RuntimeError,
        match="Redis unavailable",
    ):
        asyncio.run(processor.process(quote))

    assert db.closed is True
