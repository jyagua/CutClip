import asyncio
from pathlib import Path
from config import settings
from schemas import ViralCut, CutResult


def _ts_to_seconds(ts: str) -> str:
    parts = ts.strip().split(":")
    if len(parts) == 2:
        m, s = parts
        h = 0
    elif len(parts) == 3:
        h, m, s = parts
    else:
        raise ValueError(f"Invalid timestamp: {ts}")
    return str(int(h) * 3600 + int(m) * 60 + int(s))


async def cut_video(
    video_id: str,
    input_path: Path,
    cut: ViralCut,
    index: int,
) -> CutResult:
    output_dir = Path(settings.clips_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{video_id}_cut_{index:02d}.mp4"

    if cut.duracao <= 0:
        raise ValueError(f"Invalid duration: {cut.duracao}")

    start_sec = _ts_to_seconds(cut.start)
    cmd = [
        "ffmpeg",
        "-y",
        "-ss", start_sec,
        "-i", str(input_path),
        "-t", str(cut.duracao),
        "-c:v", "libx264",
        "-c:a", "aac",
        str(output_path),
    ]

    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    _, stderr = await proc.communicate()

    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {stderr.decode(errors='ignore')}")

    return CutResult(
        videoId=video_id,
        clipPath=str(output_path),
        start=cut.start,
        end=cut.end,
        duracao=cut.duracao,
        titulo_sugerido=cut.titulo_sugerido,
        plataforma_ideal=cut.plataforma_ideal,
        legenda=cut.legenda,
    )


async def cut_video_at_points(
    video_id: str,
    input_path: Path,
    cuts: list[ViralCut],
) -> list[CutResult]:
    tasks = [
        cut_video(video_id, input_path, cut, i)
        for i, cut in enumerate(cuts)
    ]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    valid: list[CutResult] = []
    for r in results:
        if isinstance(r, Exception):
            print(f"[ERROR] Cut failed for {video_id}: {r}")
            continue
        valid.append(r)
    return valid
