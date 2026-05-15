import asyncio
import json
from pathlib import Path
from config import settings
from schemas import VideoDTO


async def download_by_id(video_id: str) -> tuple[Path, str]:
    base = Path(settings.download_dir).resolve()
    output_path = base / f"{video_id}.mp4"
    if output_path.exists():
        return output_path, video_id

    url = f"https://youtube.com/watch?v={video_id}"

    title_proc = await asyncio.create_subprocess_exec(
        "yt-dlp", "--print", "title", url,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    tout, _ = await title_proc.communicate()
    title = tout.decode(errors="ignore").strip()

    cmd = [
        "yt-dlp",
        "-f", "bestvideo[height<=1080]+bestaudio/best[height<=1080]",
        "--merge-output-format", "mp4",
        "-o", str(output_path),
        url,
    ]

    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    _, stderr = await proc.communicate()

    if proc.returncode != 0:
        raise RuntimeError(f"yt-dlp download failed: {stderr.decode(errors='ignore')}")

    if not output_path.exists():
        raise RuntimeError(f"yt-dlp finished but file not found at {output_path}")

    return output_path, title


async def download_video(video: VideoDTO) -> Path:
    base = Path(settings.download_dir).resolve()
    output_path = base / f"{video.videoId}.mp4"
    if output_path.exists():
        return output_path

    url = f"https://youtube.com/watch?v={video.videoId}"
    cmd = [
        "yt-dlp",
        "-f", "bestvideo[height<=1080]+bestaudio/best[height<=1080]",
        "--merge-output-format", "mp4",
        "-o", str(output_path),
        url,
    ]

    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    _, stderr = await proc.communicate()

    if proc.returncode != 0:
        raise RuntimeError(f"yt-dlp failed: {stderr.decode(errors='ignore')}")

    return output_path


async def download_videos(videos: list[VideoDTO]) -> list[tuple[VideoDTO, Path]]:
    tasks = [download_video(v) for v in videos]
    paths = await asyncio.gather(*tasks, return_exceptions=True)
    result = []
    for video, path_or_err in zip(videos, paths):
        if isinstance(path_or_err, Exception):
            print(f"[ERROR] Failed to download {video.videoId}: {path_or_err}")
            continue
        result.append((video, path_or_err))
    return result
