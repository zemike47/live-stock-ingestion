import httpx

from app.config import settings


class FinnhubClient:
    BASE_URL = "https://finnhub.io/api/v1"

    def __init__(self):
        if not settings.finnhub_api_key:
            raise ValueError("FINNHUB_API_KEY is not configured")

        self.client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            timeout=10.0,
        )

    async def get_quote(self, symbol: str) -> dict:
        response = await self.client.get(
            "/quote",
            params={
                "symbol": symbol.upper(),
                "token": settings.finnhub_api_key,
            },
        )

        response.raise_for_status()
        return response.json()

    async def close(self):
        await self.client.aclose()
        
        
