import aiohttp
from app.config import settings

class DeribitClient:
    def __init__(self):
        self.base_url = settings.DERIBIT_API_BASE

    async def get_index_price(self, ticker: str) -> float:
        """Получить индексную цену для указанного тикера"""
        url = f"{self.base_url}/public/get_index_price"
        params = {"index_name": ticker.lower()}
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params, ssl=False) as resp:
                data = await resp.json()
                if resp.status == 200 and data.get("result") is not None:
                    return float(data["result"]["index_price"])
                else:
                    raise Exception(f"Deribit API error: {data}")