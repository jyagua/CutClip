import httpx
from config import settings
from schemas import VideoDTO


async def fetch_trending(max_results: int = 10) -> list[VideoDTO]:
    url = f"{settings.autocut_base_url}/api/videos/trending"
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(url, params={"maxResults": max_results})
        resp.raise_for_status()
        return [VideoDTO(**item) for item in resp.json()]
