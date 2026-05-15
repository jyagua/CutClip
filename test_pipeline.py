import asyncio
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from services.downloader import download_by_id
from services.gemini_cutter import suggest_cuts
from services.ffmpeg_cutter import cut_video_at_points


async def main():
    video_urls = [
        "https://www.youtube.com/watch?v=6Zy5VLcEbZc",
        "https://www.youtube.com/watch?v=zRtGL0-5rg4",
    ]

    for url in video_urls:
        vid = url.split("v=")[1].split("&")[0]
        print(f"\n{'='*60}")
        print(f"Processing: {vid}")
        print(f"{'='*60}")

        try:
            cuts = suggest_cuts([url], num_cuts=5)
            print(f"Gemini suggested {len(cuts)} cuts:")
            for c in cuts:
                print(f"  {c.start} -> {c.end} ({c.duracao}s): {c.titulo_sugerido}")
        except Exception as e:
            print(f"Gemini failed: {e}")
            continue

        try:
            path, title = await download_by_id(vid)
            print(f"Downloaded: {title} -> {path}")
        except Exception as e:
            print(f"Download failed: {e}")
            continue

        try:
            results = await cut_video_at_points(vid, path, cuts)
            print(f"Created {len(results)} clips:")
            for r in results:
                print(f"  {r.clipPath} ({r.duracao}s) - {r.titulo_sugerido}")
        except Exception as e:
            print(f"Cut failed: {e}")


if __name__ == "__main__":
    asyncio.run(main())
