from fastapi import APIRouter
from services.autocut_client import fetch_trending
from services.downloader import download_videos
from services.gemini_cutter import suggest_cuts
from services.ffmpeg_cutter import cut_video_at_points
from schemas import PipelineResult

router = APIRouter()


@router.post("/pipeline", response_model=list[PipelineResult])
async def run_pipeline(max_results: int = 10, num_cuts: int = 5):
    videos = await fetch_trending(max_results)
    downloaded = await download_videos(videos)

    results: list[PipelineResult] = []
    for video, path in downloaded:
        video_url = f"https://youtube.com/watch?v={video.videoId}"
        try:
            cuts = suggest_cuts([video_url], num_cuts)
        except Exception as e:
            print(f"[ERROR] Gemini failed for {video.videoId}: {e}")
            continue

        cut_results = await cut_video_at_points(video.videoId, path, cuts)
        results.append(PipelineResult(
            videoId=video.videoId,
            title=video.title,
            channelTitle=video.channelTitle,
            cuts=cut_results,
        ))

    return results
