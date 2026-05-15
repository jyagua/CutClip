from fastapi import APIRouter, HTTPException
from services.autocut_client import fetch_trending
from services.downloader import download_video, download_videos
from schemas import DownloadRequest, DownloadResult

router = APIRouter()


@router.post("/download", response_model=DownloadResult)
async def download_single(body: DownloadRequest):
    try:
        videos = await fetch_trending(max_results=50)
        match = next((v for v in videos if v.videoId == body.videoId), None)
        if match:
            path = await download_video(match)
            return DownloadResult(videoId=match.videoId, title=match.title, filePath=str(path))
    except Exception:
        pass
    from services.downloader import download_by_id
    path, title = await download_by_id(body.videoId)
    return DownloadResult(videoId=body.videoId, title=title, filePath=str(path))


@router.post("/download/batch", response_model=list[DownloadResult])
async def download_all(max_results: int = 10):
    videos = await fetch_trending(max_results)
    results = await download_videos(videos)
    return [
        DownloadResult(videoId=v.videoId, title=v.title, filePath=str(p))
        for v, p in results
    ]
