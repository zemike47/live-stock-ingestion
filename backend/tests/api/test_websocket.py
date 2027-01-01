import json
from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from app.api import websocket
from app.main import app


class FakePubSub:
    def __init__(self):
        self.subscribed_channels = []
        self.unsubscribed_channels = []
        self.closed = False

    async def subscribe(self, channel):
        self.subscribed_channels.append(channel)

    async def listen(self):
        yield {
            "type": "subscribe",
            "channel": "stock-prices",
            "data": 1,
        }

        yield {
            "type": "message",
            "channel": "stock-prices",
            "data": json.dumps({
                "symbol": "AAPL",
                "price": 250.50,
            }),
        }

    async def unsubscribe(self, channel):
        self.unsubscribed_channels.append(channel)

    async def aclose(self):
        self.closed = True


def test_websocket_receives_stock_price(monkeypatch):
    fake_pubsub = FakePubSub()

    fake_redis = MagicMock()
    fake_redis.pubsub.return_value = fake_pubsub

    monkeypatch.setattr(
        websocket,
        "redis_client",
        fake_redis,
    )

    client = TestClient(app)

    with client.websocket_connect("/ws/stocks") as ws:
        message = ws.receive_json()

        assert message["symbol"] == "AAPL"
        assert message["price"] == 250.50

    assert fake_pubsub.subscribed_channels == ["stock-prices"]
    assert fake_pubsub.unsubscribed_channels == ["stock-prices"]
    assert fake_pubsub.closed is True