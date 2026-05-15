from fastapi import APIRouter, Query
from services.autocut_client import fetch_trending
from schemas import VideoDTO

router = APIRouter()


@router.get("/trending", response_model=list[VideoDTO])
async def get_trending(max_results: int = Query(10, ge=1, le=50)):
    videos = await fetch_trending(max_results)
    return videos
