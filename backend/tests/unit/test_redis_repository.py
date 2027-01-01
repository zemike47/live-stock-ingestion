import asyncio
import json

from app.database.redis_repository import LatestStockPriceRepository


class FakeRedis:
    def __init__(self):
        self.data = {}
        self.published_messages = []

    async def set(self, key, value):
        self.data[key] = value

    async def get(self, key):
        return self.data.get(key)

    async def publish(self, channel, message):
        self.published_messages.append((channel, message))


def test_save_stores_latest_price_and_publishes(monkeypatch):
    fake_redis = FakeRedis()
    monkeypatch.setattr(
        "app.database.redis_repository.redis_client",
        fake_redis,
    )

    quote = {
        "symbol": "AAPL",
        "price": 250.50,
        "change": 1.25,
        "percentage_change": 0.5,
        "timestamp": 1735000000,
    }

    asyncio.run(LatestStockPriceRepository.save(quote))

    # Verify the latest price was stored.
    stored = json.loads(fake_redis.data["stock:AAPL"])
    assert stored == quote

    # Verify an update was published.
    assert len(fake_redis.published_messages) == 1

    channel, message = fake_redis.published_messages[0]
    assert channel == "stock-prices"
    assert json.loads(message) == quote


def test_get_latest_returns_stored_price(monkeypatch):
    fake_redis = FakeRedis()
    monkeypatch.setattr(
        "app.database.redis_repository.redis_client",
        fake_redis,
    )

    quote = {
        "symbol": "AAPL",
        "price": 250.50,
        "timestamp": 1735000000,
    }

    fake_redis.data["stock:AAPL"] = json.dumps(quote)

    result = asyncio.run(
        LatestStockPriceRepository.get_latest("AAPL")
    )

    assert result == quote


def test_get_latest_returns_none_when_missing(monkeypatch):
    fake_redis = FakeRedis()
    monkeypatch.setattr(
        "app.database.redis_repository.redis_client",
        fake_redis,
    )

    result = asyncio.run(
        LatestStockPriceRepository.get_latest("AAPL")
    )

    assert result is None