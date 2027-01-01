
from datetime import UTC, datetime
from decimal import Decimal
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app.database.dependencies import get_db
from app.database.redis_repository import LatestStockPriceRepository
from app.database.repositories import StockPriceRepository
from app.main import app


# Provide a fake database session.
def override_get_db():
    yield object()


@pytest.fixture
def client():
    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def make_stock_price():
    return SimpleNamespace(
        id=1,
        symbol="AAPL",
        price=Decimal("340.50"),
        recorded_at=datetime(
            2026, 12, 31, 10, 30, tzinfo=UTC
        ),
        source="finnhub",
    )


def make_stock_quote():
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


# --------------------------------
# POST /stocks/prices
# --------------------------------

def test_create_stock_price(client, monkeypatch):

    def fake_create(db, symbol, price, source):
        return make_stock_price()

    monkeypatch.setattr(
        StockPriceRepository,
        "create",
        fake_create,
    )

    response = client.post(
        "/stocks/prices",
        json={
            "symbol": "AAPL",
            "price": "340.50",
            "source": "finnhub",
        },
    )

    assert response.status_code == 200
    assert response.json()["symbol"] == "AAPL"
    assert response.json()["price"] == "340.50"
    assert response.json()["source"] == "finnhub"


# --------------------------------
# GET /stocks/{symbol}/latest
# --------------------------------

def test_get_latest_stock_price(client, monkeypatch):

    async def fake_get_latest(symbol):
        assert symbol == "AAPL"
        return make_stock_quote()

    monkeypatch.setattr(
        LatestStockPriceRepository,
        "get_latest",
        fake_get_latest,
    )

    response = client.get("/stocks/AAPL/latest")

    assert response.status_code == 200

    data = response.json()

    assert data["symbol"] == "AAPL"
    assert data["price"] == "340.50"
    assert data["timestamp"] == 1798664400


def test_get_latest_stock_price_not_found(client, monkeypatch):

    async def fake_get_latest(symbol):
        return None

    monkeypatch.setattr(
        LatestStockPriceRepository,
        "get_latest",
        fake_get_latest,
    )

    response = client.get("/stocks/UNKNOWN/latest")

    assert response.status_code == 404
    assert response.json()["detail"] == (
        "No price found for UNKNOWN"
    )


# --------------------------------
# GET /stocks/{symbol}/history
# --------------------------------

def test_get_stock_price_history(client, monkeypatch):

    def fake_get_history(db, symbol, limit=100):
        assert symbol == "AAPL"
        return [make_stock_price()]

    monkeypatch.setattr(
        StockPriceRepository,
        "get_history",
        fake_get_history,
    )

    response = client.get("/stocks/AAPL/history")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["symbol"] == "AAPL"
    assert data[0]["price"] == "340.50"
    assert data[0]["source"] == "finnhub"


def test_get_stock_price_history_empty(client, monkeypatch):

    def fake_get_history(db, symbol, limit=100):
        return []

    monkeypatch.setattr(
        StockPriceRepository,
        "get_history",
        fake_get_history,
    )

    response = client.get("/stocks/AAPL/history")

    assert response.status_code == 200
    assert response.json() == []
