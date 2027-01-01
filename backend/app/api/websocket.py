
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.database.redis_connection import redis_client

router = APIRouter()


@router.websocket("/ws/stocks")
async def stock_price_stream(websocket: WebSocket):
    await websocket.accept()

    pubsub = redis_client.pubsub()

    try:
        await pubsub.subscribe("stock-prices")

        print("WebSocket connected to stock-price stream.")

        async for message in pubsub.listen():
            if message["type"] == "message":
                await websocket.send_text(message["data"])

    except WebSocketDisconnect:
        print("WebSocket client disconnected.")

    finally:
        await pubsub.unsubscribe("stock-prices")
        await pubsub.aclose()
