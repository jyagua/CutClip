from fastapi import APIRouter, HTTPException
from pathlib import Path
import re
from config import settings
from services.gemini_cutter import suggest_cuts
from services.ffmpeg_cutter import cut_video_at_points
from schemas import CutSuggestRequest, CutSuggestResponse, CutRequest, CutResult

router = APIRouter()


def _extract_video_ids(urls: list[str]) -> list[str]:
    ids = []
    for url in urls:
        m = re.search(r"(?:v=|youtu\.be/|/v/|/embed/|^v=)([a-zA-Z0-9_-]{11})", url)
        if not m:
            raise HTTPException(400, f"Could not extract video ID from URL: {url}")
        ids.append(m.group(1))
    return ids


@router.post("/cuts/suggest", response_model=CutSuggestResponse)
async def suggest(body: CutSuggestRequest):
    video_ids = _extract_video_ids(body.videoUrls)
    cuts = suggest_cuts(body.videoUrls, body.numCuts)
    return CutSuggestResponse(videoUrls=body.videoUrls, videoIds=video_ids, cuts=cuts)


@router.post("/cut", response_model=list[CutResult])
async def cut(body: CutRequest):
    base = Path(settings.download_dir).resolve()
    input_path = base / f"{body.videoId}.mp4"
    if not input_path.exists():
        raise HTTPException(400,
            f"Video {body.videoId} not downloaded yet. "
            f"Call POST /download first."
        )
    results = await cut_video_at_points(body.videoId, input_path, body.cuts)
    return results
